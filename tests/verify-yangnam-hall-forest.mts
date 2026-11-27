import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const forestCode=process.env.FOREST_CODE??new URL('../src/gyeongju-forest-data.ts',import.meta.url);
const raw=await readFile(process.env.FOREST_PACK??new URL('../assets/gyeongju-forest.bin',import.meta.url));
const f=await import(String(forestCode)) as typeof import('../src/gyeongju-forest-data.ts');
const field=f.readForest(Uint8Array.from(raw).buffer);
const J=JSON.parse(await readFile(process.argv[2]??new URL('../data/yangnam-residents-hall-placement.json',import.meta.url),'utf8')) as typeof import("../data/yangnam-residents-hall-placement.json"),a=J.yaw,c=Math.cos(a),s=Math.sin(a),[E,N]=J.anchorMeters;
const seen=[],inside=[];
const poly=J.outlineLocal;function contains(x: number,y: number){let b=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const [u,v]=poly[i],[p,q]=poly[j];if((v>y)!=(q>y) && x < (p-u)*(y-v)/(q-v)+u)b=!b}return b}
for(let j=Math.floor((N-195-field.y0)/field.cell);j<Math.ceil((N+195-field.y0)/field.cell);j++)
 for(let i=Math.floor((E-195-field.x0)/field.cell);i<Math.ceil((E+195-field.x0)/field.cell);i++)
  for(const t of f.understoryCell(field,i,j)){
   const x=c*(t.x-E)+s*(t.y-N),y=-s*(t.x-E)+c*(t.y-N);
   if(Math.hypot(x,y)<100)seen.push(t);
   if(contains(x,y)||(x>=3.24&&x<=10.02&&y>=-1.77&&y<=.22))inside.push(t)
  }
assert.equal(inside.length,0);
console.log(JSON.stringify({nearbyProbedVirtualRoots:seen.length,buildingAndExteriorStairOverlap:0,forestMaskAdded:false}));
