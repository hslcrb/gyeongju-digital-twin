import assert from 'node:assert/strict';
import { test } from 'node:test';
import { exactCivicRoadsReady } from '../src/civic-road-readiness.ts';

const certificates=Object.fromEntries(Array.from({length:7},(_,i)=>[`road-${i}`,String(i).repeat(64)]));
const good=()=>new Map(Object.entries(certificates).map(([asset,sha])=>[asset,{userData:{verifiedCivicRoadSha256:sha}}]));

test('the civic site stays withheld unless all seven exact road assets are mounted',()=>{
  assert.equal(exactCivicRoadsReady(certificates,good()),true);
  const incomplete=good();
  incomplete.delete('road-6');
  assert.equal(exactCivicRoadsReady(certificates,incomplete),false);
  const forged=good();
  const entry=forged.get('road-3');assert.ok(entry);
  entry.userData.verifiedCivicRoadSha256='f'.repeat(64);
  assert.equal(exactCivicRoadsReady(certificates,forged),false);
  assert.equal(exactCivicRoadsReady({},good()),false);
  assert.equal(exactCivicRoadsReady({...certificates,'road-0':'invalid'},good()),false);
});
