import {test} from 'node:test';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
for(const [name,file] of [
 ['Najeong pavilion still fits the reference DSM and is not advertised as an active city overlay while held','verify-najeong-info.mjs'],
 ['Najeong Camp Information Pavilion retains all nearby simulated forest roots','verify-najeong-info-forest.mjs']
]){
 test(name,()=>{
  const report=execFileSync(process.execPath,[fileURLToPath(new URL(file,import.meta.url))],{encoding:'utf8'});
  JSON.parse(report);
 });
}
