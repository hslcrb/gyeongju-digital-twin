import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
for(const [name,file] of [
 ['Najeong pavilion fits the reference DSM and only becomes eligible after complete road clearance','verify-najeong-info.mjs'],
 ['Najeong Camp Information Pavilion retains all nearby simulated forest roots','verify-najeong-info-forest.mts']
]){
 test(name,()=>{
  const report=execFileSync(process.execPath,[fileURLToPath(new URL(file,import.meta.url))],{encoding:'utf8'});
  parseFixture<unknown>(report);
 });
}
