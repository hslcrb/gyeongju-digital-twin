import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {loadSource} from './load-source.mts';
const {localSiderealDegrees,horizontalDirection,approximateSolarDirection,nightDate}=await loadSource<typeof import('../src/street-astronomy.ts')>('../src/street-astronomy.ts');
const catalog=parseFixture<[number,number,number,...unknown[]][]>(readFileSync(new URL('../src/street-stars.json',import.meta.url),'utf8'));
const near=(x:number,y:number,error=.00001)=>assert.ok(Math.abs(x-y)<error,`${x} != ${y}`);

test('J2000 at Greenwich and a prime-meridian offset match mean sidereal convention',()=>{
  const t=Date.parse('2000-01-01T12:00:00Z');
  near(localSiderealDegrees(t,0),280.46061837);
  near(localSiderealDegrees(t,20),300.46061837);
});
test('astronomy axes point east for rising objects and put Polaris near the north horizon altitude of latitude',()=>{
  const sidereal=localSiderealDegrees(Date.parse(nightDate));
  const nearPole=horizontalDirection(37.95,89.26,sidereal,35.837);
  const [east,up,south]=horizontalDirection(sidereal+90,0,sidereal,35.837);
  near(east,1);near(up,0);near(south,0);
  assert.ok(nearPole[2]<-.79);
  near(nearPole[1],Math.sin(35.837*Math.PI/180),.014);
  assert.ok(catalog.filter(([,ra,dec])=>horizontalDirection(ra,dec,sidereal)[1]>.055).length>650);
  assert.equal(new Set(catalog.map(([id])=>id)).size,catalog.length);
});
test('model sun is above southwest in Gyeongju at 14:30 and below horizon at 22:00',()=>{
  const [x,y,z]=approximateSolarDirection(Date.parse('2026-11-26T05:30:00Z'));
  assert.ok(x<0&&y>.25&&z>0);
  assert.ok(approximateSolarDirection(Date.parse(nightDate))[1]<0);
});
const {startOfKoreanDay,koreanMinutes,sunsetInGyeongju,naturalFrame}=await loadSource<typeof import('../src/street-astronomy.ts')>('../src/street-astronomy.ts');
test('summer sunsets in Gyeongju are much later; magic hour uses that specific date',()=>{
  const winter=startOfKoreanDay('2026-11-26'),summer=startOfKoreanDay('2026-06-21');
  const late=sunsetInGyeongju(summer),early=sunsetInGyeongju(winter);
  assert.ok(koreanMinutes(late)-koreanMinutes(early)>105);
  assert.ok(naturalFrame(early-9*60000).warmth>.7);
  assert.notEqual(naturalFrame(early).cloudOffset,naturalFrame(late).cloudOffset);
  assert.ok(Number.isNaN(startOfKoreanDay('2026-02-31')));
});
