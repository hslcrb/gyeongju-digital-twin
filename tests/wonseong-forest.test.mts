import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {readForest, understoryCell} from '../src/gyeongju-forest-data.ts';
const bytes=(p:string)=>readFileSync(new URL('../'+p,import.meta.url));
const [x,y]=parseFixture<{projectedCenter:[number,number]}>(bytes('data/wonseong-tomb.json').toString('utf8')).projectedCenter;
const [mask]=parseFixture<{outer:[number,number][];holes:[number,number][][]}[]>(bytes('data/wonseong-forest-footprint.json').toString('utf8'));
const field=readForest(Uint8Array.from(bytes('assets/gyeongju-forest.bin')).buffer);
function inside(e:number,n:number){
 let hit=false;
 const p=mask.outer;
 for(let i=0;i<p.length-1;i++){
  const [a,b]=p[i],[c,d]=p[i+1];
  if((b>n)!==(d>n)&&e<(c-a)*(n-b)/(d-b)+a)hit=!hit;
 }
 return hit;
}
test('tomb changes the same nine ESA understory roots inside the bare mound, not the surrounding ring',()=>{
 assert.deepEqual(mask.outer[0],mask.outer.at(-1));
 for(const [a,b] of mask.outer)assert.ok(Math.abs(Math.hypot(a-x,b-y)-13)<.0001);
 let hidden=0,retained=0;
 for(let j=Math.floor((y-37-field.y0)/field.cell);j<=Math.ceil((y+37-field.y0)/field.cell);j++)
  for(let i=Math.floor((x-37-field.x0)/field.cell);i<=Math.ceil((x+37-field.x0)/field.cell);i++)
   for(const t of understoryCell(field,i,j)){
    const d=Math.hypot(t.x-x,t.y-y);
    if(inside(t.x,t.y)){assert.ok(d<13);hidden++;}
    else if(d<=37)retained++;
   }
 assert.deepEqual([hidden,retained],[9,43]);
 const app=bytes('src/main.ts').toString();
 assert.match(app,/spec\.asset==='wonseong-tomb\.glb'&&forest[\s\S]{0,120}setLocalPlantingPolygons/);
 assert.match(app,/else\{\s*if\(spec\.asset==='wonseong-tomb\.glb'\)\{\s*forest\?\.clearLocalPlantingPolygons/);
});
