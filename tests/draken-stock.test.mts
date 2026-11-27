import type {StockId} from '../src/draken-stock.ts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {loadSource} from './load-source.mts';
const {carSpacing, createStockCache, canChangeStock}=await loadSource<typeof import("../src/draken-stock.ts")>("../src/draken-stock.ts");

test('compute centre spacing from the two body lengths without double scaling',()=>{
  assert.equal(carSpacing(22.7,19.15,.35,.38),(22.7/2+19.15/2+.35)*.38);
});
test('loads only selected stock, coalesces simultaneous loads and clears failure for retry',async()=>{
  const calls:StockId[]=[];
  let broken=true;
  const load=createStockCache(async (id: StockId)=>{
    calls.push(id);
    if(id==='ktx-sancheon'&&broken)throw Error('fixture');
    return {id};
  });
  assert.deepEqual(calls,[]);
  const first=load('mugunghwa');
  assert.equal(load('mugunghwa'),first);
  assert.deepEqual(await first,{id:'mugunghwa'});
  await assert.rejects(load('ktx-sancheon'),/fixture/);
  broken=false;
  assert.deepEqual(await load('ktx-sancheon'),{id:'ktx-sancheon'});
  assert.deepEqual(calls,['mugunghwa','ktx-sancheon','ktx-sancheon']);
});
test('changing stock is forbidden during boarding countdown and motion',()=>{
  for(const phase of ['countdown','running'] as const)assert.equal(canChangeStock(phase),false);
  for(const phase of ['docked','arrived',undefined] as const)assert.equal(canChangeStock(phase),true);
});
