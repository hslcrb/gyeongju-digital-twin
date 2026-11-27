import {test} from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,readFileSync} from 'node:fs';
import {gunzipSync,gzipSync} from 'node:zlib';
import {loadSource} from './load-source.mjs';
import {createRoadPlantingAsset,encodeRoadPlantingMask,plantingRoadWidth} from '../scripts/road-planting-asset.mjs';
const {readRoadPlantingMask,decodeRoadPlantingMask}=await loadSource('../src/road-planting-mask.ts');
const raw=rows=>readRoadPlantingMask(Uint8Array.from(encodeRoadPlantingMask(rows).data).buffer);
const route=(id,t,...path)=>[id,t,[path]];
test('planting only excludes proven road interiors, keeps both shoulders and grade-separated ways',()=>{
 const mask=raw([
   route(11,{highway:'residential',width:'6 m'},[-45,0],[65,0]),
   route(12,{highway:'primary',bridge:'yes'},[-45,50],[65,50]),
   route(13,{highway:'primary',tunnel:'yes'},[-45,-50],[65,-50]),
   route(14,{highway:'service',layer:'1'},[-45,100],[65,100]),
 ]);
 assert.equal(plantingRoadWidth({highway:'primary',lanes:'6'}),18.1);
 assert.ok(mask.contains(-27,.2)&&mask.contains(31,-.2));
 for(const y of [-50,50,100,-3.01,3.01,5,28])assert.equal(mask.contains(-13,y),false,'unexpected clearing '+y);
 assert.equal(mask.contains(0,NaN),false);
 assert.equal(mask.contains(-80,.1),false);
 const empty=encodeRoadPlantingMask([route(11,{highway:'footway'},[0,0],[10,10])]);
 assert.throws(()=>readRoadPlantingMask(Uint8Array.from(empty.data).buffer));
});
test('rotated road marks true interior without leaving a large diagonal forest hole',()=>{
 const mask=raw([route(11,{highway:'primary',width:'8'},[-59,-59],[70,70])]);
 assert.ok(mask.contains(-36,-36));assert.ok(mask.contains(28,28));
 for(let x=-59;x<70;x+=.5)for(let y=x-8;y<x+9;y+=.5)if(mask.contains(x,y))
   assert.ok(Math.abs(x-y)*Math.SQRT1_2<4);
});
test('an unavailable pinned catalogue never registers a mask',()=>{
 const p=createRoadPlantingAsset(new URL('fixtures/not-installed/',import.meta.url),()=>{});
 assert.deepEqual(p.config(),{define:{__ROAD_PLANTING_MASK_REV__:'""'}});
});
const source=new URL('../data/road-detail.osm.odbl.json.gz',import.meta.url);
test('complete release emits a bounded mask from the same pinned graph as all deployed network tiles',()=>{
 if(!existsSync(source))return; // isolated local fixture; docs explicitly distinguish complete scope.
 const p=JSON.parse(gunzipSync(readFileSync(source)));
 const blob=encodeRoadPlantingMask(p.ways);
 assert.ok(blob.stats.roads>3000);
 assert.ok(blob.stats.tiles>1000);
 assert.ok(blob.stats.bytes<8_000_000);
 let logs=[];
 const plugin=createRoadPlantingAsset(new URL('../',import.meta.url),(...x)=>{logs.push(x);});
 assert.match(plugin.config().define.__ROAD_PLANTING_MASK_REV__,/^"[a-f0-9]{12}"$/,JSON.stringify(logs));
});

test('transport decompresses the exact cells and rejects a damaged gzip stream',async()=>{
 const {data}=encodeRoadPlantingMask([route(400,{highway:'primary',width:'8 m'},[-200,0],[1000,0])]);
 const zipped=gzipSync(data);
 assert.ok(zipped.length<data.length);
 const p=await decodeRoadPlantingMask(new Response(zipped));
 assert.ok(p.contains(10,.2)&&!p.contains(10,4.2));
 await assert.rejects(decodeRoadPlantingMask(new Response(zipped.subarray(0,24))));
});
