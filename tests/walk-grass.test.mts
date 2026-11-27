import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import test from 'node:test';
import {readFile} from 'node:fs/promises';
import {createGrassTrail,grassContactLife,walkGrassLife,walkGrassCapacity} from '../src/walk-grass-motion.ts';
test('no unverified vegetation, road/water rejects center and independent tufts',()=>{
 const trail=createGrassTrail(),surface=(x:number,z:number)=>x<0&&z>.001 ? .1 :undefined;
 assert.equal(trail.add(-.00001,.1,.002,0,.0004,1),false);
 assert.equal(trail.add(.001,.1,.002,0,.0004,2,surface),false);
 assert.equal(trail.add(-.00001,.1,0,0,.0004,3,surface),false);
 assert.equal(trail.add(-.00020,.1,.002,0,.0004,4,surface),true);
 assert.ok(trail.active.length>0&&trail.active.length<7);
 assert.ok(trail.active.every(v=>v.x<0&&v.z>.001&&Math.abs(v.y-.100009)<1e-10));
});
test('idle, teleports, air and unexpected heights do not create grass',()=>{
 const trail=createGrassTrail(),ground=()=>.100;
 assert.equal(trail.add(0,.1,0,0,0,1,ground),false);
 assert.equal(trail.add(0,.1,0,.021,0,2,ground),false);
 assert.equal(trail.add(0,.101,0,.0004,0,3,ground),false);
 assert.equal(trail.add(0,.1,0,.00002,0,5,()=>Infinity),false);
 assert.equal(trail.active.length,0);
});
test('localized finite pulse, immutable recent history capacity and expiry',()=>{
 const trail=createGrassTrail();
 for(let i=0;i<200;i++)trail.add(i*.00042,0,0,.00042,0,i,()=>0);
 assert.equal(trail.active.length,walkGrassCapacity);
 assert.ok(trail.active.every(t=>t.start>180));
 assert.equal(trail.expire(200),false);
 assert.equal(grassContactLife(0),1);
 assert.ok(grassContactLife(500)<grassContactLife(150));
 assert.equal(grassContactLife(walkGrassLife),0);
 assert.equal(trail.expire(200+walkGrassLife),true);
 assert.equal(trail.active.length,0);
 trail.add(0,0,0,.0004,0,1200,()=>0);trail.clear();assert.equal(trail.active.length,0);
});
test('compact stock is a single bounded authored mesh, not padded particles or a billboard image',async()=>{
 const stock=parseFixture<{p:number[];i:number[];c:number[]}>(await readFile(new URL('../src/walk-grass-stock.json',import.meta.url),'utf8'));
 assert.equal(stock.p.length,117*3);assert.equal(stock.c.length,stock.p.length);
 assert.equal(stock.i.length,126*3);
 assert.equal(Math.max(...stock.i),116);
 assert.ok(Math.max(...stock.p.filter((_,i)=>i%3===1))<.22);
 assert.ok(stock.c.every(x=>x>0&&x<.5));
});
