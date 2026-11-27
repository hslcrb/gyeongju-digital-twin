/** Pack Blender's baked kilometre positions in local metres for millimetre-scale signs. */
import type {PackDocument,PackPrimitive} from './glb-pack-types.ts';
import {readFileSync,writeFileSync,mkdtempSync,rmSync} from 'node:fs';
import {resolve,join} from 'node:path';
import {execFileSync} from 'node:child_process';
import {tmpdir} from 'node:os';
const [input,placement,output]=process.argv.slice(2);
if(!input||!placement||!output)throw Error('usage: node scripts/pack-gampo-market-local.mts <raw.glb> <placement.json> <output.glb>');
const {anchorWorld}=JSON.parse(readFileSync(placement,'utf8')) as {anchorWorld?:number[]};
if(anchorWorld?.length!==3||!anchorWorld.every(Number.isFinite))throw Error('Invalid market anchor');
const JSON_CHUNK=0x4e4f534a,BIN_CHUNK=0x004e4942;
function split(raw:Buffer){
 if(raw.readUInt32LE(0)!==0x46546c67||raw.readUInt32LE(4)!==2||raw.length!==raw.readUInt32LE(8)||raw.readUInt32LE(16)!==JSON_CHUNK)throw Error('Invalid GLB');
 const n=20+raw.readUInt32LE(12),len=raw.readUInt32LE(n);
 if(raw.readUInt32LE(n+4)!==BIN_CHUNK||n+8+len!==raw.length)throw Error('Expected one GLB binary chunk');
 return {doc:JSON.parse(raw.subarray(20,n).toString()) as PackDocument,bin:Buffer.from(raw.subarray(n+8))};
}
function combine(doc:PackDocument,bin:Buffer){
 const json=Buffer.from(JSON.stringify(doc),'utf8'),data=Buffer.alloc(Math.ceil(json.length/4)*4,0x20);
 json.copy(data);
 const head=Buffer.alloc(20),b=Buffer.alloc(8);
 head.writeUInt32LE(0x46546c67);head.writeUInt32LE(2,4);head.writeUInt32LE(28+data.length+bin.length,8);
 head.writeUInt32LE(data.length,12);head.writeUInt32LE(JSON_CHUNK,16);
 b.writeUInt32LE(bin.length);b.writeUInt32LE(BIN_CHUNK,4);
 return Buffer.concat([head,data,b,bin]);
}
const {doc,bin}=split(readFileSync(input));
if(doc.buffers?.length!==1||doc.buffers[0].uri||doc.animations?.length||doc.skins?.length||
   doc.nodes.some(n=>n.matrix||n.translation||n.scale||n.rotation||n.children||n.mesh===undefined))
 throw Error('Rebasing is only supported for an uncompressed, flat scene of baked Blender meshes');
const attrs=new Set(doc.meshes.flatMap(m=>m.primitives.map(p=>p.attributes.POSITION)));
const usedRanges:[number,number][]=[];
for(const ix of attrs){
 const a=doc.accessors[ix],v=doc.bufferViews[a.bufferView],stride=v.byteStride??12;
 if(a.componentType!==5126||a.type!=='VEC3'||a.sparse||v.buffer!==0||v.extensions||stride!==12)throw Error('Expected dedicated Float32 XYZ positions');
 const offset=(v.byteOffset??0)+(a.byteOffset??0);
 if(usedRanges.some(([s,e])=>offset<e&&s<offset+12*a.count))throw Error('Overlapping POSITION arrays');
 usedRanges.push([offset,offset+12*a.count]);
 const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];
 for(let i=0;i<a.count;i++)for(let j=0;j<3;j++){
  const p=offset+12*i+4*j,n=Math.fround((bin.readFloatLE(p)-anchorWorld[j])*1000);
  bin.writeFloatLE(n,p);lo[j]=Math.min(lo[j],n);hi[j]=Math.max(hi[j],n);
 }
 a.min=lo;a.max=hi;
}
const tmp=mkdtempSync(join(tmpdir(),'gampo-market-rebase-'));
try{
 const source=join(tmp,'expanded-local.glb'),packed=join(tmp,'packed-local.glb');
 writeFileSync(source,combine(doc,bin));
 execFileSync(process.env.GLTFPACK??resolve('node_modules/.bin/gltfpack'),
  ['-i',source,'-o',packed,'-cc','-kn','-ke','-vpf','-vp','16','-vn','12'],{stdio:'inherit'});
 const local=split(readFileSync(packed)),out=local.doc;
 for(const s of out.scenes){
  const root=out.nodes.length;
  out.nodes.push({name:'GampoMarket_MetreOrigin',translation:anchorWorld,scale:[.001,.001,.001],children:s.nodes});
  s.nodes=[root];
 }
 writeFileSync(output,combine(out,local.bin));
}finally{rmSync(tmp,{recursive:true,force:true})}
