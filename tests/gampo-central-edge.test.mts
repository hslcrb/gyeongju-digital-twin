import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {Mesh,Group} from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {syncGampoCentralEdge,type GampoCentralEdgeProof} from '../src/gampo-central-edge.ts';
const proof=JSON.parse(readFileSync(new URL('../data/gampo-central-edge-proof.json',import.meta.url),'utf8')) as GampoCentralEdgeProof;
const root=process.env.GAMPO_CENTRAL_ASSETS??fileURLToPath(new URL('../assets/',import.meta.url));
const loader=new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
async function load(name:string,sha:string){
 const b=readFileSync(join(root,name));
 assert.equal(createHash('sha256').update(b).digest('hex'),sha);
 const {scene}=await loader.parseAsync(Uint8Array.from(b).buffer,'');
 scene.userData.gampoCentralEdgeSHA=sha;return scene;
}
async function fixture(){
 const regional=await load(proof.regional,proof.regionalSHA256),local=await load(proof.owner,proof.ownerSHA256);
 const edge=regional.getObjectByName(proof.meshName);
 assert.ok(edge instanceof Mesh);
 return {edge,regional,local,layers:new Map<string,Group>([[proof.regional,regional],[proof.owner,local]])};
}
test('only 12 orphaned side triangles are removed from the exact regional asset',async()=>{
 const {edge,local,layers}=await fixture();
 const original=edge.geometry,owner=local.getObjectByName('감포_도로_아스팔트_폐합_볼륨');
 assert.ok(owner instanceof Mesh);
 const road=owner.geometry;
 assert.equal(syncGampoCentralEdge(proof,layers,true),true);
 assert.notEqual(edge.geometry,original);
 assert.equal(owner.geometry,road);
 assert.deepEqual([...edge.geometry.index!.array],[...original.index!.array].filter((_,i)=>!proof.remove.includes(Math.floor(i/3))));
 for(const k of Object.keys(original.attributes))assert.deepEqual(edge.geometry.attributes[k].array,original.attributes[k].array);
});
test('loading or missing coast/tile restores exactly the original regional side geometry', async()=>{
 const {edge,layers,local}=await fixture(),original=edge.geometry;
 assert.equal(syncGampoCentralEdge(proof,layers,false),false);
 assert.equal(edge.geometry,original);
 assert.equal(syncGampoCentralEdge(proof,layers,true),true);
 layers.delete(proof.owner);
 assert.equal(syncGampoCentralEdge(proof,layers,true),false);
 assert.equal(edge.geometry,original);
 layers.set(proof.owner,local);local.visible=false;
 assert.equal(syncGampoCentralEdge(proof,layers,true),false);
 assert.equal(edge.geometry,original);
});
test('bad source digest or index refuses all mutations',async()=>{
 const {edge,local,layers}=await fixture(),original=edge.geometry;
 assert.equal(syncGampoCentralEdge({...proof,sourceIndices:[-1,...proof.sourceIndices.slice(1)]},layers,true),false);
 assert.equal(edge.geometry,original);
 local.userData.gampoCentralEdgeSHA='changed';
 assert.equal(syncGampoCentralEdge(proof,layers,true),false);
 assert.equal(edge.geometry,original);
});
