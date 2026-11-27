import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';

test('the renderer cache comparison retains all 48 measured navigations, including the slow coast',()=>{
  const r=new URL('../docs/data/viewer-cache-browser-20261127.tsv',import.meta.url);
  const rows=readFileSync(r,'utf8').trim().split(/\r?\n/).slice(1).map(l=>l.split('\t'));
  assert.equal(rows.length,48);
  const runs=new Set();
  for(const v of rows){
    assert.equal(v.length,13);
    const key=v.slice(0,5).join('/');
    assert.ok(!runs.has(key));runs.add(key);
    assert.ok(Number(v[5])>0&&Number(v[6])>0&&Number(v[8])>0&&Number(v[9])>0);
    assert.equal(v[7],'H1');
    const ref=v[4]==='next-release';
    assert.equal(v[12],v[3]==='split'&&ref?'True':'False');
    const bs={'unsplit':[291201,291217],'split':[292033,156425]};
    const variant=v[3];assert.ok(variant==='split'||variant==='unsplit');
    assert.equal(Number(v[10]),bs[variant][ref?1:0]);
  }
  const width=rows.filter(v=>v[0]==='1280'&&v[1]==='coast'&&v[4]==='next-release');
  assert.equal(width.length,6);
  assert.ok(Math.min(...width.filter(v=>v[3]==='split').map(v=>Number(v[9])))>
    Math.max(...width.filter(v=>v[3]==='unsplit').map(v=>Number(v[9]))));
});
