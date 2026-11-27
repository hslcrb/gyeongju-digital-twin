import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {partitionForestDetail} from '../src/forest-refresh.ts';
import {crownKey,crownProfile,readForest,standAnchor,understoryCell,type Canopy,type TreeSample} from '../src/gyeongju-forest-data.ts';

function reference(active:readonly TreeSample[],primary:ReadonlySet<string>,field:Canopy,x:number,y:number,near:number){
  const keyAt=(tree:TreeSample)=>{
    const i=2*Math.floor((tree.x-field.x0)/field.cell/2);
    const j=2*Math.floor((tree.y-field.y0)/field.cell/2);
    const t=standAnchor(field,i,j,2);
    return t&&crownKey(t);
  };
  const ground=active.filter(tree=>!primary.has(crownKey(tree))&&keyAt(tree)!==crownKey(tree));
  return {
    shrub:ground.filter(tree=>crownProfile(tree).layer==='shrub'),
    under:ground.filter(tree=>crownProfile(tree).layer!=='shrub'),
    near:near?active.filter(tree=>(tree.x-x)**2+(tree.y-y)**2<near**2&&crownProfile(tree).layer==='canopy'):[],
  };
}

test('published forest: exact tree identity and order across shoreline, woodland and camera guards',()=>{
  const forest=readForest(Uint8Array.from(readFileSync(new URL('../assets/gyeongju-forest.bin',import.meta.url))).buffer);
  const calls=(source:Canopy)=>{
    const count={height:0,cover:0};
    const field:Canopy={...source,
      height(x,y){count.height++;return source.height(x,y);},
      covered(i,j){count.cover++;return source.covered(i,j);}};
    return {field,count};
  };
  const old=calls(forest),next=calls(forest);
  const primary=new Set<string>();
  for(let j=0;j<forest.rows;j+=7)for(let i=0;i<forest.cols;i+=7){
    const t=standAnchor(forest,i,j,7);if(t)primary.add(crownKey(t));
  }
  let samples=0;
  for(const [x,y] of [[460,-20],[650,120],[-15400,2900],[9000,5000],[25500,-4450],[34000,-9900]]){
    const ix=Math.floor((x-forest.x0)/forest.cell),jy=Math.floor((y-forest.y0)/forest.cell);
    const active:TreeSample[]=[];
    for(let j=jy-20;j<=jy+20;j++)for(let i=ix-20;i<=ix+20;i++)
      for(const tree of understoryCell(forest,i,j)){
        if((tree.x-x)**2+(tree.y-y)**2<456**2)active.push(tree);
      }
    const dist=(t:TreeSample)=>(t.x-x)**2+(t.y-y)**2;
    active.sort((a,b)=>dist(a)-dist(b)||a.i-b.i||a.j-b.j);
    samples+=active.length;
    for(const near of [0,234]){
      const before=reference(active,primary,old.field,x,y,near);
      const after=partitionForestDetail(active,primary,next.field,x,y,near);
      for(const tier of ['shrub','under','near'] as const){
        assert.equal(after[tier].length,before[tier].length);
        for(let i=0;i<after[tier].length;i++)assert.equal(after[tier][i],before[tier][i]);
      }
    }
  }
  assert.ok(samples>1000);
  assert.ok(next.count.height<old.count.height/2);
  assert.ok(next.count.cover<old.count.cover/2);
  console.log(JSON.stringify({samples,old:old.count,next:next.count}));
});
