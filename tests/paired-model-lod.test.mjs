import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Group,Mesh,PerspectiveCamera} from 'three';
import {loadSource} from './load-source.mjs';
const {createPairedModelLod}=await loadSource('../src/paired-model-lod.ts');
test('independent trunks and undergrowth share the same camera transition without disappearing at the boundary',()=>{
 const group=new Group();
 const near=new Mesh(),far=new Mesh(),missingNear=new Mesh();
 near.name='TestNear_tree';far.name='TestFar_tree';missingNear.name='TestFar_tuft';
 group.add(near,far,missingNear);
 const lod=createPairedModelLod(/^Test(Near|Far)_(.*)$/,k=>({
  near:k==='tuft'? .02:.05,variation:1,band:.005,far:k==='tuft'? .10:.60,
 }));
 const camera=new PerspectiveCamera();lod.install(group);
 assert.deepEqual(lod.update(camera),[1,1]);assert.ok(near.visible&&!far.visible&&missingNear.visible);
 assert.equal(lod.update(camera),undefined);
 camera.position.x=.051;assert.deepEqual(lod.update(camera),[1,1]);assert.ok(near.visible&&!far.visible);
 camera.position.x=.07;assert.deepEqual(lod.update(camera),[0,2]);assert.ok(!near.visible&&far.visible);
 camera.position.x=.2;assert.deepEqual(lod.update(camera),[0,1]);assert.ok(far.visible&&!missingNear.visible);
 camera.position.x=1;assert.deepEqual(lod.update(camera),[0,0]);assert.ok(!near.visible&&!far.visible);
});
