import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,writeFileSync,readFileSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {parse,makeTSX,build} from './build.mjs';
const fixture=`# Gyeongju Digital Twin — integrated history
## E01
- https://github.com/hslcrb/gyeongju-digital-twin/pull/157
### ko
#### 제목

근거 2 & 내용
### en
#### Heading

Evidence 2 & text
### ja
#### 題名

根拠 2 & 内容
`;
test('strict structure and numeric parity',()=>{assert.equal(parse(fixture).length,1);assert.throws(()=>parse(fixture.replace('根拠 2','根拠 3')),/Numeric parity/);assert.throws(()=>parse(fixture.replace('### ja','### ko')),/locale/);assert.throws(()=>parse(fixture+fixture.split('\n').slice(1).join('\n')),/duplicate/);});
test('unsafe URLs and raw HTML are rejected',()=>{assert.throws(()=>parse(fixture.replace('https://github.com','javascript:')),/Unsafe/);assert.throws(()=>parse(fixture.replace('Evidence 2','<script>2')),/Invalid/);});
test('TSX compiler, escaped output, language, source update and failure',()=>{const dir=mkdtempSync(join(tmpdir(),'history-test-'));try{const src=join(dir,'source.md'),out=join(dir,'out');writeFileSync(src,fixture);build(src,out);const ko=readFileSync(join(out,'index.html'),'utf8'),en=readFileSync(join(out,'en.html'),'utf8'),ja=readFileSync(join(out,'ja.html'),'utf8');assert.match(ko,/<html lang="ko">/);assert.match(en,/Evidence 2 &amp; text/);assert.match(ja,/根拠 2 &amp; 内容/);assert.match(ja,/aria-current="page"/);assert.ok(makeTSX(parse(fixture),'hash').includes('<section'));writeFileSync(src,fixture.replace('Evidence 2 & text','Updated 2 & text'));build(src,out);assert.match(readFileSync(join(out,'en.html'),'utf8'),/Updated 2/);assert.match(readFileSync(join(out,'index.html'),'utf8'),/근거 2/);const before=readFileSync(join(out,'en.html'),'utf8');writeFileSync(src,fixture.replace('### ja','### xx'));assert.throws(()=>build(src,out),/locale/);assert.equal(readFileSync(join(out,'en.html'),'utf8'),before);}finally{rmSync(dir,{recursive:true,force:true});}});
