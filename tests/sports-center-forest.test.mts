import {parseFixture} from './fixture-json.mts';
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const code=process.env.FOREST_CODE??new URL('../src/gyeongju-forest-data.ts',import.meta.url);
const a:typeof import('../src/gyeongju-forest-data.ts')=await import(String(code));
import type {TreeSample} from '../src/gyeongju-forest-data.ts';
const file=process.env.FOREST_PACK??new URL('../assets/gyeongju-forest.bin',import.meta.url);
const forest=a.readForest(Uint8Array.from(await readFile(file)).buffer);
const rows=parseFixture<typeof import('../data/sports-center-forest-footprint.json')>(await readFile(new URL('../data/sports-center-forest-footprint.json',import.meta.url),'utf8'));
const [p]=rows;const pts=p.outer;
assert.deepEqual(pts[0],pts.at(-1));assert.equal(p.holes.length,0);
const touched:TreeSample[]=[];
const X=pts.reduce((s,q)=>s+q[0]/5,0),Y=pts.reduce((s,q)=>s+q[1]/5,0);
for(let j=Math.floor((Y-110-forest.y0)/forest.cell);j<Math.ceil((Y+110-forest.y0)/forest.cell);j++)
 for(let i=Math.floor((X-110-forest.x0)/forest.cell);i<Math.ceil((X+110-forest.x0)/forest.cell);i++)
   for(const t of a.understoryCell(forest,i,j))touched.push(t);
function inRing(t:TreeSample,ring:number[][]){
 let found=false;
 for(let i=1;i<ring.length;i++){
   const [ax,ay]=ring[i-1],[bx,by]=ring[i];
   if((ay>t.y)!==(by>t.y)&&t.x<(bx-ax)*(t.y-ay)/(by-ay)+ax)found=!found;
 }
 return found
}
const retained=(mounted:boolean)=>touched.filter(t=>!mounted||!inRing(t,pts));
const inside=touched.filter(t=>inRing(t,pts));
assert.equal(inside.length,3);
assert.deepEqual(inside.map(a.crownKey).sort(),['12038:12156','12039:12168','12040:12158']);
assert.equal(retained(true).length,touched.length-3);
assert.deepEqual(retained(false),touched);
assert.deepEqual(retained(true),touched.filter(t=>!inside.includes(t)));
console.log(JSON.stringify({probedVirtualCrownRoots:touched.length,underRoof:inside.length,outsideUnchanged:retained(true).length,allRetainedOnFailure:retained(false).length}));
