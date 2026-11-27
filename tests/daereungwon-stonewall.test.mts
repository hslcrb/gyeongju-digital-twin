import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
test('Daereungwon stone wall retains exact city, central road, streetscape and park clearances',()=>{
 const u=new URL('../scripts/verify-daereungwon-stonewall.mts',import.meta.url);
 const j=parseFixture<{previewClearanceTriangles:number;roofGradeProbeCount:number;postFitProbes:number}>(execFileSync(process.execPath,[fileURLToPath(u)],{encoding:'utf8'}));
 assert(j.previewClearanceTriangles>200000&&j.roofGradeProbeCount>=327&&j.postFitProbes>10000);
});
