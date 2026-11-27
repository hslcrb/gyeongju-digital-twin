import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
test('housing pilot retains auditable 101/102 roof, 15-storey model and unedited host buildings and road',()=>{
 const p=parseFixture<{packedBytes:number;footingsChecked:number;crossLayerProofTriangles:number}>(execFileSync(process.execPath,[fileURLToPath(new URL('../scripts/verify-hwangseong-hyundai-housing.mts',import.meta.url))],{encoding:'utf8'}));
 assert(p.packedBytes<40000&&p.footingsChecked>300&&p.crossLayerProofTriangles>90000);
});
