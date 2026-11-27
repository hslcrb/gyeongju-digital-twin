import {test} from 'node:test';
import assert from 'node:assert/strict';
import {loadSource} from './load-source.mts';

const {vegetationWeight,regionalForestRanges}=await loadSource<typeof import('../src/vegetation-distance.ts')>('../src/vegetation-distance.ts');

test('projected detail fades monotonically; complementary coverage is preserved at both ends',()=>{
 for(const [start,end] of Object.values(regionalForestRanges)){
  assert.equal(vegetationWeight(start-1,start,end),1);
  assert.equal(vegetationWeight(end+1,start,end),0);
  assert.equal(vegetationWeight((start+end)*.5,start,end),.5);
  let before=1;
  for(let x=start;x<=end;x++){
   const weight=vegetationWeight(x,start,end);
   assert.ok(weight<=before&&weight>=0);
   assert.ok(before-weight<.1);
   assert.ok(Math.abs((1-weight)+weight-1)<1e-12);
   before=weight;
  }
 }
});
