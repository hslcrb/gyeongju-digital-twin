import {Mesh} from 'three';
import assert from 'node:assert/strict';
import {readFile,stat} from 'node:fs/promises';
import {join,resolve} from 'node:path';
import {test} from 'node:test';
const root=process.env.HW_POCKET_DELIVERY??resolve('.');
const hostDir=process.env.HW_POCKET_HOST??join(root,'assets');
const plan=JSON.parse(await readFile(join(root,'data','hwangridan-pocket-plan.json'),'utf8'));
const asset=join(root,'assets','hwangridan-pocket-streetscape.glb');
import {bounds, geoms, load, proveHwangridanPocket} from '../scripts/hwangridan-pocket-readiness.ts';
test('packed pocket GLB has physical slab, stonework, landscape, and packed photo materials',async()=>{
 const [scene]=await load(asset);const stat0=await stat(asset);assert(stat0.size<1_030_000,stat0.size+' bytes');
 assert(scene.getObjectByName('hwangridan-pocket-focus'));
 const names: string[]=[],map=new Set(); let tri=0,meshes=0;
 const [x0,x1,y0,y1]=bounds(plan.footprint);
 scene.traverse(o=>{
  names.push(o.name);
  if(!(o instanceof Mesh))return;meshes++;if(o.material.map)assert(o.geometry.attributes.uv?.count>0);
  if(o.material.map)map.add(o.material.map);
  geoms(o,t=>{
   tri++;
   for(const [x,y,h] of t){
    assert(x>x0-.1&&x<x1+.2&&y>y0-.2&&y<y1+.2,JSON.stringify([o.name,x,y,h]));
    assert(h>83.55&&h<91.1,JSON.stringify([o.name,x,y,h]));
   }
  });
 });
 for(const label of ['IndividualGraniteWalkingSlabs','PhysicalStreetEdgeStone','PocketParkStoneAndClayWall','OverlappingGiwaCaps','GabionFillAndAshlar','GalvanizedGabionWire','DormantTreesTrunksAndBranching','LanternInlay'])assert(names.some(n=>n.includes(label)),label+JSON.stringify(names));
 assert(map.size>=3);assert(tri>38_000&&tri<75_000,String(tri));console.log({meshBatches:meshes,triangles:tri,pbrScans:map.size,assetBytes:stat0.size});
});
test('no projection overlap with immutable host road, shop or surrounding construction',async()=>{
 const result=await proveHwangridanPocket(hostDir,plan,asset);assert(result.ready&&result.narrowPhaseComparisons>0);console.log(result);
});
