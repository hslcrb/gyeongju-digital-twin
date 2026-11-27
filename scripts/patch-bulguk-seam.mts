import assert from 'node:assert/strict';
import type {PackDocument} from './glb-pack-types.ts';
import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
import {Matrix3,Vector3} from 'three';
import {MeshoptEncoder} from 'meshoptimizer';
import {names,subset,seamRect,decode,newAttributes,seamMesh} from './bulguk-seam-geometry.mts';
export const baselineTempleSHA='960700cf0d1316ac33915d781e1b34c13286400b67960af65dd975ece30557a4';
export const baselineRegionalSHA='b2e79981c04bf62e4ec4c8206dc733eb985987b83d953fd7ea3ad4bec4c8b880';
const sha=(b:Buffer)=>createHash('sha256').update(b).digest('hex');
const align4=(b:Buffer,withByte=0)=>b.length%4?Buffer.concat([b,Buffer.alloc(4-b.length%4,withByte)]):b;
function gltf(b:Buffer){
 assert.equal(b.toString('ascii',0,4),'glTF');assert.equal(b.readUInt32LE(4),2);assert.equal(b.readUInt32LE(8),b.length);
 const j=b.readUInt32LE(12),binOffset=20+j;assert.equal(b.toString('ascii',16,20),'JSON');
 assert.equal(b.readUInt32LE(binOffset+4),0x004e4942);assert.equal(binOffset+8+b.readUInt32LE(binOffset),b.length);
 return {d:JSON.parse(b.subarray(20,20+j).toString()) as PackDocument,bin:b.subarray(binOffset+8)};
}
function makeGLB(d:PackDocument,B:Buffer){
 const J=align4(Buffer.from(JSON.stringify(d)),0x20),bin=align4(B),h=Buffer.alloc(20),k=Buffer.alloc(8);
 h.write('glTF');h.writeUInt32LE(2,4);h.writeUInt32LE(20+J.length+8+bin.length,8);h.writeUInt32LE(J.length,12);h.write('JSON',16);
 k.writeUInt32LE(bin.length,0);k.writeUInt32LE(0x004e4942,4);return Buffer.concat([h,J,k,bin]);
}
export async function patchBulgukSeam(temple:Buffer,region:Buffer){
 assert.equal(sha(temple),baselineTempleSHA,'Unchecked temple bytes; do not apply this revision');
 assert.equal(sha(region),baselineRegionalSHA,'Unchecked regional terrain; do not apply this revision');
 const [T,R]=await Promise.all([decode(temple),decode(region)]);
 const o=seamMesh(T.scene.getObjectByName(names.temple)),r=seamMesh(R.scene.getObjectByName(names.region));
 assert(o.isMesh&&r.isMesh);assert.deepEqual(o.material.color.toArray(),[1,1,1]);assert.deepEqual(r.material.color.toArray(),[1,1,1]);
 const L=subset(o),S=subset(r),change=newAttributes(L,S),ass=T.parser.associations.get(o) as {meshes?:number;primitives?:number}|undefined;
 assert(ass?.meshes!==undefined&&ass.primitives!==undefined);
 const meshIndex=ass.meshes,primIndex=ass.primitives,indexedCount=o.geometry.attributes.position.count;
 assert(indexedCount===L.vertices.length&&new Set(L.sourceIDs).size===indexedCount&&indexedCount===36839);
 assert(change.computed>4500&&change.computed<7700);
 const {d,bin}=gltf(temple),pr=d.meshes[meshIndex].primitives[primIndex],oldA={...pr.attributes};
 const cv=o.geometry.attributes.color,n=o.geometry.attributes.normal,dc=new Uint16Array(indexedCount*4),dn=new Float32Array(indexedCount*3);
 const M=new Matrix3().getNormalMatrix(o.matrixWorld).invert(),V=new Vector3(); 
 for(let i=0;i<L.vertices.length;i++){
  const j=L.sourceIDs[i],n1=change.norms[i],c1=change.colors[i];
  if(change.mask[i]){V.set(...n1).applyMatrix3(M).normalize();dn.set(V.toArray(),3*j)}
  else dn.set([n.getX(j),n.getY(j),n.getZ(j)],3*j);
  dc.set([...c1.map(u=>Math.round(u*65535)),Math.round(cv.getW(j)*65535)],4*j);
 }
 // EXT_meshopt_compression: accessors use the existing empty fallback buffer; the original BIN bytes are never moved or altered.
 await MeshoptEncoder.ready;
 const chips:Buffer[]=[],base=bin.byteLength,b0=d.buffers[0],fallback=d.buffers[1];
 assert.equal(base,b0.byteLength);
 function add(view:Float32Array|Uint16Array,bytesPer:number,type:number,nComponents:string,normalized?:boolean){
  const source=new Uint8Array(view.buffer),codec=MeshoptEncoder.encodeGltfBuffer(source,indexedCount,bytesPer,'ATTRIBUTES'),
        length=codec.byteLength,off=base+chips.reduce((s,b)=>s+b.length,0);
  const idx=d.bufferViews.length;
  const bv={buffer:1,byteOffset:fallback.byteLength,byteLength:source.byteLength,byteStride:bytesPer,target:34962,
   extensions:{EXT_meshopt_compression:{buffer:0,byteOffset:off,byteLength:length,byteStride:bytesPer,count:indexedCount,mode:'ATTRIBUTES'}}};
  d.bufferViews.push(bv);fallback.byteLength+=source.byteLength;chips.push(align4(Buffer.from(codec)));
  const ac=d.accessors.length;
  d.accessors.push({bufferView:idx,componentType:type,count:indexedCount,type:nComponents,normalized});
  return ac;
 }
 pr.attributes.NORMAL=add(dn,12,5126,'VEC3');
 pr.attributes.COLOR_0=add(dc,8,5123,'VEC4',true);
 const B=Buffer.concat([bin,...chips]);b0.byteLength=B.byteLength;
 const output=makeGLB(d,B);
 const meta={scope:'inside-existing-apron-strip shader attributes only; immutable all geometry/transforms and all other objects',rect:seamRect,
   spanM:change.span,target:o.name,meshIndex,primIndex,count:indexedCount,updated:change.computed,oldAccessors:oldA,newAccessors:pr.attributes,baseTempleSHA:sha(temple),baseRegionalSHA:sha(region),outputSHA:sha(output),extraBytes:output.length-temple.length,maxAddedWorldNormalDegrees:change.maxNormal,maxLinearRGBDelta:change.maxColor};
 return {output,meta,oldLocal:L,baseRegional:S,change};
}
if(process.argv[1]&&pathToFileURL(process.argv[1]).href===import.meta.url){
 const [T,R,dest,M,context]=process.argv.slice(2),p=await patchBulgukSeam(await readFile(T),await readFile(R));
 await writeFile(dest,p.output);await writeFile(M,JSON.stringify(p.meta,null,2)+'\n');
 if(context)await writeFile(context,JSON.stringify({b:p.oldLocal,r:p.baseRegional,n:p.change.norms,c:p.change.colors,meta:p.meta}));
 console.log(p.meta);
}
