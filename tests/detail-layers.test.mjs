import assert from 'node:assert/strict';
import {test} from 'node:test';
import {loadSource} from './load-source.mjs';
const {createLayerController, strictGlb}=await loadSource('../src/detail-layers.ts');

const gampo={asset:'gampo.glb',revision:'x',replacesRegional:true,note:'감포'};
const education={asset:'education-exteriors.glb',revision:'y',replacesRegional:false,note:'학교'};
const failure=new Error('offline');

test('a stale completion may be cached but cannot replace the current place', async()=>{
  const calls=[];
  const view=[];
  let resolve;
  const older=new Promise(done=>{resolve=done});
  const ctl=createLayerController(spec=>{
    calls.push(spec.asset);
    return spec===gampo?older:Promise.resolve('교육');
  },update=>view.push(update));
  const a=ctl.select(gampo);
  await ctl.select(education);
  resolve('항구');
  await a;
  assert.equal(view.at(-1).model,'교육');
  await ctl.select(gampo);
  assert.equal(view.at(-1).model,'항구');
  assert.deepEqual(calls,['gampo.glb','education-exteriors.glb']);
  await ctl.select();
  assert.deepEqual(view.at(-1),{phase:'regional'});
});

test('a failed detail request does not poison retries or hide the base',async()=>{
  let tries=0, view;
  const ctl=createLayerController(()=>++tries===1 ? Promise.reject(failure) : Promise.resolve('항구'),
    update=>view=update);
  await ctl.select(gampo);
  assert.equal(view.phase,'error');
  assert.equal(view.reason,failure);
  await ctl.select(gampo);
  assert.equal(view.phase,'ready');
  assert.equal(view.model,'항구');
});

test('GLB header rejects wrong version, non-GLB bodies, and truncation',()=>{
  const sample=new ArrayBuffer(20);
  const header=new DataView(sample);
  header.setUint32(0,0x46546c67,true);
  header.setUint32(4,2,true);
  header.setUint32(8,20,true);
  assert.doesNotThrow(()=>strictGlb(sample));
  assert.throws(()=>strictGlb(sample.slice(0,19)),/Incomplete/);
  header.setUint32(8,25,true);
  assert.throws(()=>strictGlb(sample),/Invalid/);
  header.setUint32(8,20,true);
  header.setUint32(4,1,true);
  assert.throws(()=>strictGlb(sample),/Invalid/);
  header.setUint32(4,2,true);
  header.setUint32(0,0x3c68746d,true);
  assert.throws(()=>strictGlb(sample),/Invalid/);
});
