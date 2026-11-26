import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {deepEqual,equal,ok,rejects} from 'node:assert/strict';
import {decodeEditableGlb} from '../scripts/world-editable-glb.mjs';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=asset=>readFile(new URL('../assets/'+asset+'.glb',import.meta.url));
const json=b=>JSON.parse(b.subarray(20,20+b.readUInt32LE(12)));
const bin=b=>b.subarray(28+b.readUInt32LE(12));
function view(binary,o){return binary.subarray(o.byteOffset??0,(o.byteOffset??0)+o.byteLength);}
test('native imports keep actual embedded pixels, instance transforms and every expanded mesh buffer',async()=>{
 const original=await read('gyerim-woodland'),decoded=await decodeEditableGlb(original);
 const j=json(original),d=json(decoded),binIn=bin(original),binOut=bin(decoded);
 ok(j.images.length>0);ok(j.extensionsUsed.includes('EXT_meshopt_compression'));
 deepEqual(d.images,j.images);deepEqual(d.nodes,j.nodes);deepEqual(d.materials,j.materials);
 equal(d.buffers.length,1);ok(d.extensionsUsed.includes('EXT_mesh_gpu_instancing'));
 ok(!d.extensionsUsed.includes('EXT_meshopt_compression'));
 ok(!d.extensionsRequired?.includes('EXT_meshopt_compression'));
 await MeshoptDecoder.ready;
 for(let i=0;i<j.bufferViews.length;i++){
   const input=j.bufferViews[i], output=d.bufferViews[i];
   const c=input.extensions?.EXT_meshopt_compression;
   if(c){
     const ref=new Uint8Array(c.count*c.byteStride);
     MeshoptDecoder.decodeGltfBuffer(ref,c.count,c.byteStride,view(binIn,c),c.mode,c.filter);
     deepEqual(view(binOut,output),Buffer.from(ref));
   }else deepEqual(view(binOut,output),view(binIn,input));
   equal(output.byteOffset%4,0);equal(output.buffer,0);
 }
});
test('uncompressed embedded GLBs pass through and a truncated header cannot create broken output',async()=>{
 const leaf=await read('forest-leaf-lod');
 equal(await decodeEditableGlb(leaf),leaf);
 await rejects(decodeEditableGlb(leaf.subarray(0,25)),/GLB/);
});
