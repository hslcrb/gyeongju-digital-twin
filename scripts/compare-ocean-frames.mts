import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
const [before,after,width='1280']=process.argv.slice(2);
assert.ok(before&&after&&Number(width)>0,'usage: node scripts/compare-ocean-frames.mts BEFORE AFTER [WIDTH]');
for(const location of ['regional','coast']){
 const name=width+'-'+location+'.png';
 const a=readFileSync(resolve(before,name)),b=readFileSync(resolve(after,name));
 assert.ok(a.equals(b),name+' differs from the reference');
 console.log(name,createHash('sha256').update(b).digest('hex'),'byte-identical');
}
