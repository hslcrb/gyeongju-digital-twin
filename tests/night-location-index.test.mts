import assert from 'node:assert/strict';
import {existsSync,readFileSync} from 'node:fs';
import {test} from 'node:test';
const root=new URL('../docs/photo-gallery/',import.meta.url);
const body=readFileSync(new URL('NIGHT-LOCATION-INDEX-20261127.ko.md',root),'utf-8');
test('the overnight catalogue counts unique site scopes and every named evidence link exists',()=>{
  const sections=[...body.matchAll(/^## (.+) \((\d+)\)\n([\s\S]*?)(?=^## |$(?![\s\S]))/gm)];
  assert.equal(sections.length,6);
  const names:string[]=[];
  for(const [,section,declared,content] of sections){
    const rows=[...content.matchAll(/^- \[([^\]]+)\]/gm)];
    assert.equal(rows.length,Number(declared),section);
    names.push(...rows.map(r=>r[1]));
  }
  assert.equal(names.length,101);
  assert.equal(new Set(names).size,101);
  assert.equal(Number(sections[0][2]),4);
  assert.ok(!names.some(s=>/캠핑장 안내실|십원빵/.test(s)));
  const bad=[...body.matchAll(/\]\(([^):]+\.md)\)/g)].map(m=>m[1]).filter(p=>!existsSync(new URL(p,root)));
  assert.deepEqual(bad,[]);
});
