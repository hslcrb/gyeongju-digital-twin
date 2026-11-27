import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
for(const [name,file] of [
 ['Oedong Public Market is placed on the current DSM without road or existing civic overlap','verify-oedong.mjs'],
 ['Oedong Public Market retains all nearby simulated forest roots','verify-oedong-forest.mjs']
]){
 test(name,()=>{
  const report=execFileSync(process.execPath,[fileURLToPath(new URL(file,import.meta.url))],{encoding:'utf8'});
  parseFixture<unknown>(report);
 });
}
