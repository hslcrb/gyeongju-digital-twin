import type {ProxyFaceSpec} from '../src/proxy-triangles.ts';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import {deepEqual,equal,ok,rejects} from 'node:assert/strict';
import {decodeEditableGlb} from '../scripts/world-editable-glb.mts';
import {deriveGyochonCurrentProxy} from '../scripts/derive-gyochon-proxy-triangles.ts';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const read=(asset: string)=>readFile(new URL('../assets/'+asset+'.glb',import.meta.url));
type Segment={byteOffset?:number;byteLength:number};
type ProofDocument={
 images:unknown[]; nodes:{name?:string;mesh:number}[]; materials:unknown[]; buffers:unknown[];
 meshes:{primitives:{indices:number}[]}[];
 accessors:{bufferView:number;count:number;componentType:number;byteOffset?:number}[];
 bufferViews:(Segment & {byteOffset:number;buffer:number;extensions?:{EXT_meshopt_compression?:Segment & {count:number;byteStride:number;mode:string;filter:string}}})[];
 extensionsUsed:string[];extensionsRequired?:string[];extras:Record<string,unknown>;
};
const json=(b:Buffer)=>JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12))) as ProofDocument;
const bin=(b:Buffer)=>b.subarray(28+b.readUInt32LE(12));
function view(binary:Buffer,o:Segment){return binary.subarray(o.byteOffset??0,(o.byteOffset??0)+o.byteLength);}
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

test('the Blender preparation applies only the 82 verified Gyochon faces while the released city file is untouched',async()=>{
 const {applyEditableFaceExclusion}=await import('../scripts/world-editable-glb.mts');
 const base=await read('city-detail'),u=await decodeEditableGlb(base);
 const g=await deriveGyochonCurrentProxy(base);
 const v=await applyEditableFaceExclusion(base,g);
 const a=json(u),b=json(v);
 equal(b.extras.gyochonExcludedFaceCount,82);
 const index=(doc:ProofDocument,data:Buffer,n:string)=>{
   const node=doc.nodes.find(x=>x.name?.replaceAll('/','')===n);ok(node,n);
   const acc=doc.accessors[doc.meshes[node.mesh].primitives[0].indices];
   const view=doc.bufferViews[acc.bufferView],idx=acc.componentType===5125?4:2,at=(view.byteOffset??0)+(acc.byteOffset??0);
   return Array.from({length:acc.count},(_,i)=>data.readUIntLE(at+i*idx,idx));
 };
 for(const [k,ids] of Object.entries(g.trianglesByMesh)){
   const skip=new Set(ids);deepEqual(index(b,bin(v),k),index(a,bin(u),k).filter((_,i)=>!skip.has(Math.floor(i/3))));
 }
 deepEqual(index(b,bin(v),'terrainland'),index(a,bin(u),'terrainland'));
 await rejects(applyEditableFaceExclusion(await read('gyeongju'),g),/SHA/);
});


test('an equivalent city GLB with a different SHA is proven again, never accepted by substituting the hash label',async()=>{
 const base=await read('city-detail'),expanded=await decodeEditableGlb(base);
 const a=await deriveGyochonCurrentProxy(base),b=await deriveGyochonCurrentProxy(expanded);
 ok(a.cityDetailSha256!==b.cityDetailSha256);deepEqual(b.ownerTriangles,a.ownerTriangles);
 deepEqual(b.meshCounts,a.meshCounts);
 const damaged=await read('gyeongju');
 await rejects(deriveGyochonCurrentProxy(damaged),/owner/i);
});

test('native preparation applies both checked facade owners on shared existing materials without losing either',async()=>{
 const base=await read('city-detail');
 const {applyEditableFaceExclusion,uniteEditableFaceSpecs}=await import('../scripts/world-editable-glb.mts');
 const {deriveBusCurrentProxy}=await import('../scripts/derive-gyochon-proxy-triangles.ts');
 const [a,b]=await Promise.all([deriveGyochonCurrentProxy(base),deriveBusCurrentProxy(base)]);
 const g=uniteEditableFaceSpecs({'gyochon-choi-exterior':a,'gyeongju-bus-terminals-exterior':b});
 deepEqual(g.counts,{'gyochon-choi-exterior':82,'gyeongju-bus-terminals-exterior':47});
 equal(Object.values(g.spec.trianglesByMesh).flat().length,129);
 const doc=json(await applyEditableFaceExclusion(base,g.spec,g.counts));
 deepEqual(doc.extras.cityOwnerExcludedFaceCount,g.counts);
 equal(doc.extras.cityOwnerOriginalSha256,g.spec.cityDetailSha256);
});

test('native and web agree on all three independent city facade owners',async()=>{
 const base=await read('city-detail');
 const {applyEditableFaceExclusion,uniteEditableFaceSpecs}=await import('../scripts/world-editable-glb.mts');
 const {deriveBusCurrentProxy,deriveEupseongCurrentProxy}=await import('../scripts/derive-gyochon-proxy-triangles.ts');
 const [a,b,c]=await Promise.all([deriveGyochonCurrentProxy(base),deriveBusCurrentProxy(base),deriveEupseongCurrentProxy(base)]);
 const g=uniteEditableFaceSpecs({'gyochon-choi-exterior':a,'gyeongju-bus-terminals-exterior':b,'gyeongju-eupseong-exterior':c});
 deepEqual(g.counts,{'gyochon-choi-exterior':82,'gyeongju-bus-terminals-exterior':47,'gyeongju-eupseong-exterior':22});
 equal(Object.values(g.spec.trianglesByMesh).flat().length,151);
 const doc=json(await applyEditableFaceExclusion(base,g.spec,g.counts));
 deepEqual(doc.extras.cityOwnerExcludedFaceCount,g.counts);
});

test('native preparation and runtime can use four independently verified facade owners without duplicating indices',async()=>{
 const base=await read('city-detail');
 const {applyEditableFaceExclusion,uniteEditableFaceSpecs}=await import('../scripts/world-editable-glb.mts');
 const {deriveBusCurrentProxy,deriveEupseongCurrentProxy}=await import('../scripts/derive-gyochon-proxy-triangles.ts');
 const {deriveSorabolCurrentProxy}=await import('../scripts/derive-sorabol-current-proxy.ts');
 const [a,b,c]=await Promise.all([deriveGyochonCurrentProxy(base),deriveBusCurrentProxy(base),deriveEupseongCurrentProxy(base)]);
 const d=await deriveSorabolCurrentProxy(base,[a,b,c]);
 ok(d);
 const g=uniteEditableFaceSpecs({'gyochon-choi-exterior':a,'gyeongju-bus-terminals-exterior':b,'gyeongju-eupseong-exterior':c,'sorabol-cultural-hall-exterior':d});
 equal(Object.values(g.spec.trianglesByMesh).flat().length,173);
 const doc=json(await applyEditableFaceExclusion(base,g.spec,g.counts));
 deepEqual(doc.extras.cityOwnerExcludedFaceCount,g.counts);
 equal(g.counts['sorabol-cultural-hall-exterior'],22);
});

test('fifth city owner matches the historic gable independently and all 189 indices stay disjoint',async()=>{
 const base=await read('city-detail');
 const {applyEditableFaceExclusion,uniteEditableFaceSpecs}=await import('../scripts/world-editable-glb.mts');
 const {deriveBusCurrentProxy,deriveEupseongCurrentProxy}=await import('../scripts/derive-gyochon-proxy-triangles.ts');
 const {deriveSorabolCurrentProxy}=await import('../scripts/derive-sorabol-current-proxy.ts');
 const {deriveHyanggyoCurrentProxy}=await import('../scripts/derive-hyanggyo-current-proxy.ts');
 const [a,b,c]=await Promise.all([deriveGyochonCurrentProxy(base),deriveBusCurrentProxy(base),deriveEupseongCurrentProxy(base)]);
 const d=await deriveSorabolCurrentProxy(base,[a,b,c]);ok(d);
 const e=await deriveHyanggyoCurrentProxy(base,[a,b,c,d]);ok(e);
 const g=uniteEditableFaceSpecs({'gyochon-choi-exterior':a,'gyeongju-bus-terminals-exterior':b,'gyeongju-eupseong-exterior':c,'sorabol-cultural-hall-exterior':d,'hyanggyo-daeseongjeon-exterior':e});
 equal(Object.values(g.spec.trianglesByMesh).flat().length,189);
 const doc=json(await applyEditableFaceExclusion(base,g.spec,g.counts));
 deepEqual(doc.extras.cityOwnerExcludedFaceCount,g.counts);
 equal(g.counts['hyanggyo-daeseongjeon-exterior'],16);
});

test('sixth owner of the Lifelong Family Center follows the current city and retains all unrelated 211 faces',async()=>{
 const data=await read('city-detail');
 const {applyEditableFaceExclusion,uniteEditableFaceSpecs}=await import('../scripts/world-editable-glb.mts');
 const {deriveBusCurrentProxy,deriveEupseongCurrentProxy}=await import('../scripts/derive-gyochon-proxy-triangles.ts');
 const {deriveSorabolCurrentProxy}=await import('../scripts/derive-sorabol-current-proxy.ts');
 const {deriveHyanggyoCurrentProxy}=await import('../scripts/derive-hyanggyo-current-proxy.ts');
 const {deriveLifelongCurrentProxy}=await import('../scripts/derive-lifelong-current-proxy.ts');
 const first=await Promise.all([deriveGyochonCurrentProxy(data),deriveBusCurrentProxy(data),deriveEupseongCurrentProxy(data)]);
 const fourth=await deriveSorabolCurrentProxy(data,first);ok(fourth);
 const fifth=await deriveHyanggyoCurrentProxy(data,[...first,fourth]);ok(fifth);
 const sixth=await deriveLifelongCurrentProxy(data,[...first,fourth,fifth]);ok(sixth);
 const members=['gyochon-choi-exterior','gyeongju-bus-terminals-exterior','gyeongju-eupseong-exterior','sorabol-cultural-hall-exterior','hyanggyo-daeseongjeon-exterior','gyeongju-lifelong-family-exterior-city'];
 const proof=uniteEditableFaceSpecs(Object.fromEntries(members.map((m,i)=>[m,[...first,fourth,fifth,sixth][i]])));
 equal(Object.values(proof.spec.trianglesByMesh).flat().length,211);
 const doc=json(await applyEditableFaceExclusion(data,proof.spec,proof.counts));
 deepEqual(doc.extras.cityOwnerExcludedFaceCount,proof.counts);
 equal(proof.counts['gyeongju-lifelong-family-exterior-city'],22);
});

test('the two Hwangnam Bread front wings add only their 20 faces to the previous 211 city faces',async()=>{
 const data=await read('city-detail');
 const {applyEditableFaceExclusion,uniteEditableFaceSpecs}=await import('../scripts/world-editable-glb.mts');
 const {deriveBusCurrentProxy,deriveEupseongCurrentProxy}=await import('../scripts/derive-gyochon-proxy-triangles.ts');
 const extra=await Promise.all([
  import('../scripts/derive-sorabol-current-proxy.ts'),import('../scripts/derive-hyanggyo-current-proxy.ts'),
  import('../scripts/derive-lifelong-current-proxy.ts'),import('../scripts/derive-hwangnam-bread-current-proxy.ts'),
 ]);
 const names=['gyochon-choi-exterior','gyeongju-bus-terminals-exterior','gyeongju-eupseong-exterior','sorabol-cultural-hall-exterior',
   'hyanggyo-daeseongjeon-exterior','gyeongju-lifelong-family-exterior-city','hwangnam-bread-main-exterior'];
 const specs:ProxyFaceSpec[]=await Promise.all([deriveGyochonCurrentProxy(data),deriveBusCurrentProxy(data),deriveEupseongCurrentProxy(data)]);
 const fns=[extra[0].deriveSorabolCurrentProxy,extra[1].deriveHyanggyoCurrentProxy,extra[2].deriveLifelongCurrentProxy,extra[3].deriveHwangnamBreadCurrentProxy];
 for(const [i,derive] of fns.entries()){
   const checked=await derive(data,specs);ok(checked,names[i+3]);specs.push(checked);
 }
 const proof=uniteEditableFaceSpecs(Object.fromEntries(names.map((m,i)=>[m,specs[i]])));
 equal(Object.values(proof.spec.trianglesByMesh).flat().length,231);
 const doc=json(await applyEditableFaceExclusion(data,proof.spec,proof.counts));
 deepEqual(doc.extras.cityOwnerExcludedFaceCount,proof.counts);
 equal(proof.counts['hwangnam-bread-main-exterior'],20);
});
