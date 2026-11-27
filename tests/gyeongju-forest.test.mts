import {glbFixture} from './glb-fixture.mts';
import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {test} from 'node:test';
import {loadSource} from './load-source.mts';
const forestFunctions=await loadSource<typeof import('../src/gyeongju-forest-data.ts')>('../src/gyeongju-forest-data.ts');
const {readForest,seed,speciesAt,treeBlock,treeSpecies,understoryCell,woodlandDensity}=forestFunctions;
const read=(n:string)=>readFileSync(new URL('../'+n,import.meta.url));
const region=read('assets/gyeongju-forest.bin');
const manifest=parseFixture<typeof import('../data/gyeongju-forest-coverage.json')>((read('data/gyeongju-forest-coverage.json')).toString('utf8'));
const forest=readForest(region.buffer.slice(region.byteOffset,region.byteOffset+region.byteLength));
const sha=(value:Buffer|string)=>createHash('sha256').update(value).digest('hex');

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
  const stock=parseFixture<typeof import('../data/gyeongju-tree-stock.json')>((read('data/gyeongju-tree-stock.json')).toString('utf8'));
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

test('understory varies in density and orientation without escaping the observed forest',()=>{
  const counts=new Set(), local=new Set();
  let sampled=0;
  for(let j=32;j<forest.rows;j+=27)for(let i=31;i<forest.cols;i+=23){
    const cells=understoryCell(forest,i,j);
    if(!forest.covered(i,j)){assert.equal(cells.length,0);continue;}
    counts.add(cells.length);
    for(const t of cells){
      assert.equal(Math.floor((t.x-forest.x0)/forest.cell),i);
      assert.equal(Math.floor((t.y-forest.y0)/forest.cell),j);
      assert.equal(t.h,forest.height(t.x,t.y));
      local.add(Math.floor(t.x-forest.x0)%24);sampled++;
    }
    assert.ok(woodlandDensity(forest,i,j)>=.08);
  }
  assert.ok(sampled>500&&local.size>20&&counts.size>5);
});

test('a distant stand representative uses the exact same canonical crown as the close model',()=>{
  const {standAnchor,crownKey}=forestFunctions;
  let matched=0;
  for(let j=14;j<forest.rows;j+=39)for(let i=17;i<forest.cols;i+=31){
    const cell=treeBlock(forest,i,j,7),anchor=standAnchor(forest,i,j,7);
    if(!cell){assert.equal(anchor,null);continue;}
    const medium=standAnchor(forest,cell.i,cell.j,1);
    const close=understoryCell(forest,cell.i,cell.j)[0];
    assert.ok(medium&&anchor);assert.equal(crownKey(anchor),crownKey(medium));
    assert.deepEqual(anchor,close);matched++;
  }
  assert.ok(matched>400);
});

test('mature canopy, saplings and brush remain distinct and retain one exact height across LOD',()=>{
  const {standAnchor,crownProfile,treeDimensions}=forestFunctions;
  const seen=new Set();
  let tall=0;
  for(let j=37;j<forest.rows;j+=21)for(let i=37;i<forest.cols;i+=19){
    const items=understoryCell(forest,i,j);
    if(!items.length)continue;
    const root=standAnchor(forest,i,j,1);assert.ok(root);const canonical=crownProfile(root);
    assert.equal(canonical.layer,'canopy');
    assert.deepEqual(canonical,crownProfile(items[0]));
    if(items[0].species==='pine'||items[0].species==='oak'){
      assert.ok(canonical.height>=16&&canonical.height<=29);
      tall++;
    }
    for(const t of items){
      const r=crownProfile(t);
      seen.add(r.layer);
      const [lo,hi]=treeDimensions[t.species][r.layer];
      assert.ok(r.height>=lo&&r.height<=hi);
      if(r.layer==='shrub')assert.ok(r.height<4&&r.width>1);
      if(r.layer==='canopy')assert.ok(r.height>=12);
    }
  }
  assert.deepEqual([...seen].sort(),['canopy','sapling','shrub']);
  assert.ok(tall>1000);
});

test('Blender packed alpha-leaf asset provides species tier meshes and a close replacement oak crown, not solids',()=>{
  const glb=read('assets/forest-leaf-lod.glb');
  assert.equal(glb.readUInt32LE(0),0x46546c67);
  assert.ok(glb.length<120000);
  const j=glbFixture(glb);
  assert.ok(j.images);assert.equal(j.images.length,1);
  assert.equal(j.images[0].mimeType,'image/png');
  assert.ok(Number.isInteger(j.images[0].bufferView));
  assert.equal(j.materials[0].alphaMode,'MASK');
  assert.equal(j.materials[0].doubleSided,true);
  assert.equal(j.nodes.length,17);
  const closeOak=j.nodes.find(n=>n.name==='leaf_oak_close');
  assert.ok(closeOak?.mesh!==undefined);
  const closeIndices=j.meshes[closeOak.mesh].primitives[0].indices;assert.ok(closeIndices!==undefined);
  assert.equal(j.accessors[closeIndices].count,88*3);
  for(const kind of treeSpecies)for(const [tier,tri] of Object.entries({far:4,mid:22,under:30,shrub:8})){
    const node=j.nodes.find(n=>n.name===`leaf_${kind}_${tier}`);
    assert.ok(node);
    assert.ok(node.mesh!==undefined);const [p]=j.meshes[node.mesh].primitives;
    assert.equal((p.indices!==undefined?j.accessors[p.indices].count:0),tri*3);
    assert.ok(Number.isInteger(p.attributes.TEXCOORD_0));
    assert.ok((j.accessors[p.attributes.POSITION].max?.[1]??0)>.9,'Blender mesh exports Y-up crowns');
  }
});
