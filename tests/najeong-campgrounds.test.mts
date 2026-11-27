import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
const file=(p:string)=>fileURLToPath(new URL('../'+p,import.meta.url));
test('original campground meshes follow the actual coast and leave the tested roadway and shore free',()=>{
 const json=execFileSync(process.execPath,[file('scripts/verify-najeong-campgrounds.mjs'),file('assets/'),
   file('assets/najeong-campgrounds-city.glb'),file('data/najeong-campgrounds-metrics.json')],{encoding:'utf8'});
 const proof=parseFixture<{shoreOverlaps:number;roadOverlapTriangles:number;gradeSamples:number}>(json);
 assert.equal(proof.shoreOverlaps,0);assert.equal(proof.roadOverlapTriangles,0);
 assert.ok(proof.gradeSamples>4000);
});
