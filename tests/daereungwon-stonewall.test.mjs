import {test} from 'node:test';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
test('Daereungwon stone wall retains exact city, central road, streetscape and park clearances',()=>{
 const u=new URL('../scripts/verify-daereungwon-stonewall.mjs',import.meta.url);
 const j=JSON.parse(execFileSync(process.execPath,[fileURLToPath(u)],{encoding:'utf8'}));
 assert(j.previewClearanceTriangles>200000&&j.roofGradeProbeCount>=327&&j.postFitProbes>10000);
});
