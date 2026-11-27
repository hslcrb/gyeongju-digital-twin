import assert from 'node:assert/strict';
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {spawnSync} from 'node:child_process';
import {test} from 'node:test';
import {fileURLToPath} from 'node:url';

const script=fileURLToPath(new URL('../scripts/rebuild-verified-blender.mts',import.meta.url));
const run=(arg:string)=>spawnSync(process.execPath,[script,arg],{encoding:'utf8'});
test('the one-command exporter never overwrites an existing Blender file',()=>{
 const dir=mkdtempSync(join(tmpdir(),'gyeongju-rebuild-'));
 try{
  const out=join(dir,'owner.blend');
  const sentinel=Buffer.from([1,2,4,8]);
  writeFileSync(out,sentinel);
  const got=run(out);
  assert.notEqual(got.status,0);
  assert.match(got.stderr,/Output already exists/);
  assert.deepEqual(readFileSync(out),sentinel);
 }finally{rmSync(dir,{recursive:true,force:true});}
});
test('the same exporter rejects a non-Blend path before opening any model',()=>{
 const got=run('this-test-must-create-nothing.png');
 assert.notEqual(got.status,0);
 assert.match(got.stderr,/Provide one new output \.blend path/);
});
