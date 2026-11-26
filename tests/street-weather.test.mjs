import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import ts from 'typescript';
const text=path=>readFileSync(new URL('../'+path,import.meta.url),'utf8');
const presets=JSON.parse(text('src/gyeongju-sky-presets.json'));
const source=text('src/street-weather.ts').replace(
  "import presets from './gyeongju-sky-presets.json';", 'const presets='+JSON.stringify(presets)+';');
const {weatherFamily,chooseWeatherPreset,sampleForecast}=await import('data:text/javascript;base64,'+
  Buffer.from(ts.transpileModule(source,{compilerOptions:{module:ts.ModuleKind.ESNext,target:ts.ScriptTarget.ES2022}}).outputText).toString('base64'));
const day=Date.parse('2026-11-26T05:30Z');
const clear={code:0,cover:3,visibility:45000,precipitation:0};
test('hourly forecast aligns to KST and rejects missing/corrupt values',()=>{
  const f={hourly:{time:['2026-11-26T14:00'],weather_code:[0],cloud_cover:[25],visibility:[6000],precipitation:[.1]}};
  assert.deepEqual(sampleForecast(f,day),{code:0,cover:25,visibility:6000,precipitation:.1});
  assert.equal(sampleForecast(f,day+3600000),undefined);
  f.hourly.weather_code=[44];assert.equal(sampleForecast(f,day),undefined);
});
test('WMO condition and actual daylight select a different Blender-authored family',()=>{
  assert.equal(weatherFamily(clear,25),'clear');
  assert.equal(weatherFamily(clear,1),'golden');
  assert.equal(weatherFamily(clear,-17),'night');
  assert.equal(weatherFamily({...clear,code:61},1),'rain');
  assert.equal(weatherFamily({...clear,code:45,visibility:400},19),'fog');
  assert.equal(weatherFamily({...clear,code:73},17),'snow');
  assert.equal(weatherFamily({...clear,cover:89},14),'overcast');
});
test('every family has twelve unique presets, reused deterministically within one KST date',()=>{
  assert.equal(Object.keys(presets).length,8);
  for(const v of Object.values(presets)){assert.equal(v.length,12);assert.equal(new Set(v.map(row=>row.id)).size,12);}
  const choose=(time)=>chooseWeatherPreset(time,26,clear).variant;
  assert.equal(choose(day).id,choose(day+1200000).id);
  assert.equal(new Set(Array.from({length:12},(_,i)=>choose(day+86400000*i).id)).size,12);
});
