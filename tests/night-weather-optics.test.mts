import assert from 'node:assert/strict';
import {test} from 'node:test';
import {nightWeatherOptics} from '../src/night-weather-optics.ts';

const clear={code:0,cover:4,visibility:45_000,precipitation:0};
const example=(changes:Partial<typeof clear>)=>({...clear,...changes});
test('night presets retain clear and missing-forecast sky while cloud can still hide stars',()=>{
  const noChange={veil:0,depth:0,starTransmission:1,scatter:0};
  assert.deepEqual(nightWeatherOptics(undefined,-20),noChange);
  assert.deepEqual(nightWeatherOptics(clear,-20),noChange);
  assert.deepEqual(nightWeatherOptics(example({cover:100}),15),noChange);
  const overcast=nightWeatherOptics(example({code:3,cover:92}),-20);
  assert.ok(overcast.veil>0&&overcast.starTransmission<1&&overcast.depth===0);
});
test('fog at night reduces nearby visibility and masks stars even if cloud cover is low',()=>{
  const thin=nightWeatherOptics(example({code:45,visibility:980}),-20);
  const thick=nightWeatherOptics(example({code:48,visibility:150}),-20);
  assert.ok(thin.depth>.2&&thick.depth>thin.depth&&thick.starTransmission<thin.starTransmission);
  assert.ok(thick.veil>.7&&thick.starTransmission<.1);
  assert.ok(nightWeatherOptics(example({code:0,visibility:450}),-20).depth>.25);
});
test('rain and snow reduce star transmission without being mislabeled as astronomical daytime',()=>{
  const drizzle=nightWeatherOptics(example({code:51,precipitation:.12,visibility:10_000}),-20);
  const heavy=nightWeatherOptics(example({code:65,precipitation:7,visibility:10_000}),-20);
  const snow=nightWeatherOptics(example({code:75,precipitation:1,visibility:5000}),-20);
  assert.ok(heavy.veil>drizzle.veil&&heavy.depth>drizzle.depth&&heavy.starTransmission<drizzle.starTransmission);
  assert.ok(snow.scatter>heavy.scatter&&snow.starTransmission<1);
});
test('night optics enter gradually below the light horizon and never exceed derived bounds',()=>{
  const fog=example({code:48,visibility:0,precipitation:100,cover:100});
  const atSunset=nightWeatherOptics(fog,-4);
  const inTwilight=nightWeatherOptics(fog,-6);
  const inNight=nightWeatherOptics(fog,-12);
  assert.ok(atSunset.veil<inTwilight.veil&&inTwilight.veil<inNight.veil);
  for(const v of [atSunset,inTwilight,inNight])
    for(const term of Object.values(v))assert.ok(term>=0&&term<=1);
});
