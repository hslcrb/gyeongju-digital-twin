import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {test} from 'node:test';
import {loadSource} from './load-source.mjs';
const {readForest,seed,speciesAt,treeBlock,treeSpecies}=await loadSource('../src/gyeongju-forest-data.ts');
const read=n=>readFileSync(new URL('../'+n,import.meta.url));
const region=read('assets/gyeongju-forest.bin');
const manifest=JSON.parse(read('data/gyeongju-forest-coverage.json'));
const forest=readForest(region.buffer.slice(region.byteOffset,region.byteOffset+region.byteLength));
const sha=value=>createHash('sha256').update(value).digest('hex');

test('actual WorldCover mask agrees with manifest and spans all four sectors',()=>{
  assert.equal(sha(region),manifest.outputSha256);
  assert.equal(forest.coverage,manifest.treeCoverCells);
  assert.equal(Object.keys(manifest.sourceTiles).length,4);
  assert.equal(Object.values(manifest.cellsBySector).reduce((a,b)=>a+b,0),forest.coverage);
  assert.ok(Object.values(manifest.cellsBySector).every(n=>n>150000));
  assert.ok(manifest.classifiedAreaKm2>900&&manifest.classifiedAreaKm2<1000);
  assert.equal(forest.covered(-1,0),false);
  assert.equal(forest.covered(forest.cols,forest.rows),false);
  assert.throws(()=>readForest(region.subarray(0,124).buffer.slice(region.byteOffset,region.byteOffset+124)));
});
test('stand samples respect mapped forest cells and the same DSM at every deterministic position',()=>{
  for(let j=0;j<forest.rows;j+=35)for(let i=0;i<forest.cols;i+=35){
    const v=treeBlock(forest,i,j,7);
    if(!v)continue;
    assert.ok(forest.covered(v.i,v.j));
    assert.ok(v.i>=i&&v.i<i+7&&v.j>=j&&v.j<j+7);
    assert.equal(v.h,forest.height(v.x,v.y));
    assert.ok(Number.isFinite(v.h)&&v.h<2800);
  }
  assert.equal(seed(37,12,4),seed(37,12,4));
  const types=new Set(Array.from({length:12000},(_,i)=>speciesAt(i%111,(i/111)|0,66)));
  assert.deepEqual([...types].sort(),[...treeSpecies].sort());
});
test('every named species has its own verified CC0 payload stored in the site',()=>{
  const stock=JSON.parse(read('data/gyeongju-tree-stock.json'));
  assert.deepEqual(Object.keys(stock.assets).sort(),[...treeSpecies].sort());
  for(const [species,asset] of Object.entries(stock.assets)){
    const glb=read('assets/forest-'+species+'.glb');
    assert.equal(glb.readUInt32LE(0),0x46546c67);
    assert.equal(glb.readUInt32LE(8),glb.length);
    assert.equal(sha(glb),asset.sha256);
    assert.equal(asset.license,'CC0-1.0');
    assert.ok(glb.length>60000);
  }
});
