import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const json=<T,>(p:string)=>parseFixture<T>(readFileSync(new URL('../'+p,import.meta.url),'utf8'));

test('the active atomic extension retains the original documented river views and grows only south',()=>{
 const prior=json<{rectM:[number,number,number,number]}>('data/seocheon-left-bank.odbl.json').rectM;
 const now=json<{rectM:[number,number,number,number]}>('data/seocheon-corridor.odbl.json').rectM;
 const style=json<number[]>('src/seocheon-left-bank-cut.json');
 const ids=json<{id:string}[]>('src/seocheon-left-bank-places.json').map(v=>v.id);
 assert.deepEqual(ids,['seocheon-left-bank','seocheon-reed-meadow']);
 assert.equal(now[0],prior[0]);assert.equal(now[2],prior[2]);assert.equal(now[3],prior[3]);
 assert.ok(prior[1]-now[1]>159&&prior[1]-now[1]<160);
 assert.deepEqual(style,[now[0]/1000,-now[3]/1000,now[2]/1000,-now[1]/1000]);
});
