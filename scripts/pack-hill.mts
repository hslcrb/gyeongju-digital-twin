// Meshopt storage, shared geometry and identical paired-node placement.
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
if(far.size!==5)throw Error('expected five genuine far prototypes');
const focus=j.nodes.find(n=>n.name==='danseok-hill-wood-edge-focus');
if(!focus)throw Error('no shared world anchor');
focus.children=focus.children!.filter(i=>!removed.has(i));
for(const idx of [...focus.children]){
 const n=j.nodes[idx], m=n.name?.match(/^Pine_(\d)_(\d+)$/);
 if(!m)continue;
 const mesh=far.get('pine_'+m[1]);if(mesh===undefined)throw Error(n.name+' no far prototype');
 const key='single_'+m[1]+'_'+m[2];
 n.name='DanseokRidgeNear_'+key;
 focus.children.push(j.nodes.length);j.nodes.push({...n,name:'DanseokRidgeFar_'+key,mesh});
}
if(j.buffers.length!==1||j.images?.length)throw Error('expected a single self-contained geometry input');
const E='EXT_meshopt_compression';const parts:Uint8Array[]=[];let offset=0,original=0;
const color=new Set(),normal=new Set(),position=new Set();
for(const m of j.meshes)for(const p of m.primitives){position.add(p.attributes.POSITION);if(p.attributes.COLOR_0!==undefined)color.add(p.attributes.COLOR_0);if(p.attributes.NORMAL!==undefined)normal.add(p.attributes.NORMAL);}

for(let i=0;i<j.bufferViews.length;i++){
 const v=j.bufferViews[i],aa=j.accessors.filter(a=>a.bufferView===i);if(aa.length!==1)throw Error('expected one accessor/view');
 const a=aa[0],aid=j.accessors.indexOf(a);
 let s=v.byteLength/a.count;
 let filter="NONE";
 const mode=v.target===34963?'INDICES':'ATTRIBUTES';
 if(!Number.isInteger(s)||a.byteOffset||s<1)throw Error('unsupported accessor packing');
 let src=binary.subarray(v.byteOffset??0,(v.byteOffset??0)+v.byteLength);
 if((color.has(aid)||normal.has(aid))&&a.componentType===5126&&a.type==='VEC3'&&s===12){
   const quant=Buffer.alloc(4*a.count),signed=normal.has(aid);
   for(let k=0;k<a.count;k++){
     for(let c=0;c<3;c++){
       const f=src.readFloatLE(k*12+c*4);
       const val=Math.round((signed?Math.max(-1,Math.min(1,f)):Math.max(0,Math.min(1,f)))*(signed?127:255));
       if(signed)quant.writeInt8(val,k*4+c);else quant[k*4+c]=val;
     }
     if(!signed)quant[k*4+3]=255;
   }
   a.type=signed?'VEC3':'VEC4';a.componentType=signed?5120:5121;a.normalized=true;
   delete a.min;delete a.max;
   src=quant;s=4;v.byteStride=s;
 }
 v.byteOffset=original;v.byteLength=src.length;original+=(src.length+3)&~3;
 const originalAttributes=src;
 if(position.has(aid)){
   const attrs=new Float32Array(a.count*3);
   for(let k=0;k<attrs.length;k++)attrs[k]=src.readFloatLE(k*4);
   const p=MeshoptEncoder.encodeFilterExp(attrs,a.count,s,18,'SharedComponent');
   src=Buffer.from(p);filter="EXPONENTIAL";
 }
 const enc=MeshoptEncoder.encodeGltfBuffer(src,a.count,s,mode);
 const proof=Buffer.alloc(src.length);MeshoptDecoder.decodeGltfBuffer(proof,a.count,s,enc,mode,'NONE');
 if(!proof.equals(src))throw Error('compression round-trip failed on '+i);
 if(filter!=='NONE'){
  MeshoptDecoder.decodeGltfBuffer(proof,a.count,s,enc,mode,filter);
  for(let k=0;k<a.count*3;k++)if(!Number.isFinite(proof.readFloatLE(k*4))||Math.abs(proof.readFloatLE(k*4)-originalAttributes.readFloatLE(k*4))>1e-6)throw Error('position drift > 1 mm');
 }
 v.buffer=1;
 v.extensions={[E]:{buffer:0,byteOffset:offset,byteLength:enc.byteLength,byteStride:s,count:a.count,mode,filter}};
 parts.push(enc);const pad=Buffer.alloc((4-enc.byteLength%4)%4);parts.push(pad);offset+=enc.byteLength+pad.length;
}
j.buffers=[{byteLength:offset},{byteLength:original,extensions:{[E]:{fallback:true}}}];
j.extensionsUsed=[...new Set([...(j.extensionsUsed??[]),E,'KHR_mesh_quantization'])];j.extensionsRequired=[...new Set([...(j.extensionsRequired??[]),E,'KHR_mesh_quantization'])];
let json=Buffer.from(JSON.stringify(j));json=Buffer.concat([json,Buffer.alloc((4-json.length%4)%4,32)]);
const pre=Buffer.alloc(20);pre.write('glTF');pre.writeUInt32LE(2,4);pre.writeUInt32LE(28+json.length+offset,8);pre.writeUInt32LE(json.length,12);pre.write('JSON',16);
const bh=Buffer.alloc(8);bh.writeUInt32LE(offset);bh.write('BIN\0',4);
await writeFile(out,Buffer.concat([pre,json,bh,...parts]));
