import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {applyEditableFaceExclusion,uniteEditableFaceSpecs} from '../scripts/world-editable-glb.mjs';
import {loadSource} from './load-source.mjs';
const {prepareLayeredProxyExclusion}=await loadSource('../src/proxy-triangles.ts');
const read=p=>readFileSync(new URL('../'+p,import.meta.url));
const source=read('assets/gampo.glb');
const owner=JSON.parse(read('src/gampo-office-proxy.json'));
const sha=createHash('sha256').update(source).digest('hex');
const parse=bytes=>new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(bytes).buffer,'');
const header=b=>JSON.parse(b.toString('utf8',20,20+b.readUInt32LE(12)));

test('only ten Gampo host triangles are replaced, both in the browser and in a prepared Blender GLB',async()=>{
 assert.equal(sha,owner.cityDetailSha256);
 const made=uniteEditableFaceSpecs({'gampo-office':owner});
 assert.deepEqual(made.counts,{'gampo-office':10});
 const updated=await applyEditableFaceExclusion(source,made.spec,made.counts);
 assert.deepEqual(header(updated).extras.cityOwnerExcludedFaceCount,{'gampo-office':10});
 assert.equal(header(updated).extras.cityOwnerOriginalSha256,sha);
 const [{scene},{scene:editable}]=await Promise.all([parse(source),parse(updated)]);
 const runtime=prepareLayeredProxyExclusion(scene,{'gampo-office':owner},sha);
 assert.ok(runtime);
 const originals=[];
 scene.traverse(o=>{if(o.isMesh)originals.push(o);});
 const arrays=new Map(originals.map(x=>[x.name,{idx:x.geometry.index,counts:[...x.geometry.index.array]}]));
 runtime.showOwners(['gampo-office']);
 for(const node of originals){
   const n=node.name,removed=new Set(owner.trianglesByMesh[n]??[]);
   const before=arrays.get(n);
   const expected=before.counts.filter((_,i)=>!removed.has(Math.floor(i/3)));
   assert.deepEqual([...node.geometry.index.array],expected);
   assert.deepEqual([...editable.getObjectByName(n).geometry.index.array],expected);
   if(!removed.size)assert.equal(node.geometry.index,before.idx);
 }
 runtime.showOwners([]);
 for(const x of originals)assert.equal(x.geometry.index,arrays.get(x.name).idx);
 assert.equal(createHash('sha256').update(source).digest('hex'),sha);
});

test('overlapping exact owners or mismatched host bytes fail closed without consumption of the geometry',async()=>{
 const {scene}=await parse(source);
 const nodeName=Object.keys(owner.trianglesByMesh)[0],node=scene.getObjectByName(nodeName),idx=node.geometry.index;
 assert.equal(prepareLayeredProxyExclusion(scene,{first:owner,overlapping:owner},sha),undefined);
 assert.equal(prepareLayeredProxyExclusion(scene,{first:owner},'unexpected'),undefined);
 assert.throws(()=>uniteEditableFaceSpecs({first:owner,overlapping:owner}),/ownership overlap/i);
 await assert.rejects(()=>applyEditableFaceExclusion(source,{...owner,cityDetailSha256:'unexpected'}),/sha mismatch/i);
 assert.equal(node.geometry.index,idx);
});
