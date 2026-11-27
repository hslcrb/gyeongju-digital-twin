import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync} from 'node:fs';

import {makeBoundaryPositions,createBoundaryVisibility,type BoundarySnapshot,type BoundaryStatus} from '../src/admin-boundary-data.ts';

test('city rings, holes and shared divisions drape above the terrain without changing coordinates',()=>{
 const out=makeBoundaryPositions({city:[[[0,0],[240,0],[90,180],[0,0]],[[5,5],[10,5],[10,10],[5,5]]],
   divisions:[[[10,5],[510,-15]]]},(x,z)=>.071+x*.12-z*.042,120);
 assert.ok(out.city.length>=30);
 assert.equal(out.divisions.length,30);
 assert.deepEqual(out.city.slice(0,3),[0,.08099999999999999,0]);
 assert.equal(out.city.at(-3),.005);
 assert.equal(out.city.at(-1),-.005);
 for(const line of [out.city,out.divisions])for(let i=0;i<line.length;i+=3){
   assert.ok(line[i+1]>.071+line[i]*.12-line[i+2]*.042);
 }
});

test('default off; an off/on race reuses the pending layer and never leaves it visible after Off',async()=>{
 let done: ((s:string)=>void)|undefined;let count=0;const visibility:[string,boolean][]=[];const state:BoundaryStatus[]=[];
 const ctl=createBoundaryVisibility<string>(()=>{count++;return new Promise(r=>done=r)},(layer,on)=>visibility.push([layer,on]),value=>state.push(value));
 assert.equal(ctl.requested,false);assert.equal(count,0);
 const first=ctl.show(true);await Promise.resolve();
 await ctl.show(false);assert.ok(done);done('overlay');await first;
 assert.equal(ctl.requested,false);assert.deepEqual(visibility,[['overlay',false]]);
 await ctl.show(true);
 assert.equal(count,1);assert.equal(visibility.at(-1)?.[1],true);
 assert.equal(state.at(-1),'ready');
});

test('a failed asset can be retried without changing the scene',async()=>{
 let count=0;const states:BoundaryStatus[]=[];
 const ctl=createBoundaryVisibility(async()=>{if(++count===1)throw Error('expired');return {}},()=>{},s=>states.push(s));
 await ctl.show(true);
 assert.equal(ctl.requested,false);assert.equal(states.at(-1),'error');
 await ctl.show(true);assert.equal(states.at(-1),'ready');assert.equal(count,2);
});

test('snapshot contains all current Eup/Myeon/Dong identifiers, multipart city boundary and internal divisions',()=>{
 const src=parseFixture<BoundarySnapshot>(readFileSync(new URL('../src/gyeongju-admin-boundaries.json',import.meta.url),'utf8'));
 assert.equal(src.units.length,22);
 assert.equal(new Set(src.units.map(u=>u.name)).size,22);
 assert.equal(src.units.filter(u=>u.name.endsWith('읍')).length,4);
 assert.equal(src.units.filter(u=>u.name.endsWith('면')).length,8);
 assert.equal(src.units.filter(u=>u.name.endsWith('동')).length,10);
 assert.ok(src.units.some(u=>u.name==='황오동'));
 assert.ok(!src.units.some(u=>u.name==='중부동'));
 assert.ok(src.city.length>=2&&src.divisions.length>10);
 for(const r of src.city)assert.deepEqual(r[0],r.at(-1));
 assert.ok(makeBoundaryPositions(src,()=>0).divisions.length>400);
});

test('administrative boundaries are linked with the entry, never fetched on click',()=>{
 const app=readFileSync(new URL('../src/main.ts',import.meta.url),'utf8');
 assert.match(app,/import\s*\{[^}]*createAdminBoundary[^}]*\}\s*from\s*['"]\.\/admin-boundary['"]/);
 assert.doesNotMatch(app,/await\s+import\(['"]\.\/admin-boundary['"]\)/);
});
