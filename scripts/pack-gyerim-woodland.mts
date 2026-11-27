// Restore collision/render names for the two independently authored trail meshes
// after optimizing unnamed GPU-instanced canopy batches. Shared accessors are kept.
import type {PackDocument,PackPrimitive} from './glb-pack-types.ts';
import {readFileSync,writeFileSync} from 'node:fs';
const [input,output]=process.argv.slice(2);
const src=readFileSync(input), end=20+src.readUInt32LE(12);
if(src.toString('ascii',0,4)!=='glTF'||src.toString('ascii',16,20)!=='JSON')throw Error('Expected GLB 2');
const json=JSON.parse(src.toString('utf8',20,end)) as PackDocument;
const matName=(p:PackPrimitive)=>p.material===undefined?'':json.materials[p.material]?.name??'';
const main=json.nodes.find(n=>n.mesh!==undefined&&json.meshes[n.mesh].primitives.some(p=>matName(p).startsWith('Weathered path')));
if(!main||main.extensions||main.translation||main.scale||main.rotation)throw Error('Expected shared world-space trail mesh');
const combined=json.meshes[main.mesh!];
const side=combined.primitives.filter(p=>matName(p)==='Packed trail edge');
const top=combined.primitives.filter(p=>matName(p).startsWith('Weathered path'));
if(top.length!==5||side.length!==1||combined.primitives.length!==6)throw Error('Unexpected path material groups');
json.meshes[main.mesh!]={primitives:top,name:'Gyerim_walkway_gravel'};
const body=json.meshes.push({primitives:side,name:'Gyerim_walkway_edges_and_base'})-1;
main.name='Gyerim_walkway_gravel';
json.scenes[json.scene??0].nodes.push(json.nodes.push({mesh:body,name:'Gyerim_walkway_edges_and_base'})-1);
const data=Buffer.from(JSON.stringify(json));
const pad=Buffer.alloc((4-data.length%4)%4,32);
const head=Buffer.from(src.subarray(0,20));
head.writeUInt32LE(data.length+pad.length,12);
head.writeUInt32LE(20+data.length+pad.length+src.length-end,8);
writeFileSync(output,Buffer.concat([head,data,pad,src.subarray(end)]));
