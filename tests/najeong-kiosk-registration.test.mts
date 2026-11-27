import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
test('Najeong booth clears exact formerly colliding asphalt faces without changing the roads',()=>{
 const target=fileURLToPath(new URL('../scripts/verify-najeong-kiosk-registration.mjs',import.meta.url));
 const r=parseFixture<{originalIntersectionPairs:number;registeredIntersectionPairs:number;minimumReferenceRoadProjectionGapM:number;minimumCampgroundProjectionGapM:number;missingExactTileClosesGate:boolean}>(execFileSync(process.execPath,[target],{encoding:'utf8'}));
 assert.equal(r.originalIntersectionPairs,5);
 assert.equal(r.registeredIntersectionPairs,0);
 assert.ok(r.minimumReferenceRoadProjectionGapM>.09);
 assert.ok(r.minimumCampgroundProjectionGapM>1);
 assert.equal(r.missingExactTileClosesGate,true);
});
