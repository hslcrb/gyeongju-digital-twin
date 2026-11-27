import assert from 'node:assert/strict';
import test from 'node:test';
import {worldStreamOrder} from '../src/world-stream-priority.ts';

type Spec={asset:string;priority:number;focusOnly?:boolean};
const spec=(asset:string,priority:number,focusOnly=false):Spec=>({asset,priority,focusOnly});
const assets=[
  spec('background.glb',-10),
  spec('road-network-northeast.glb',22),
  spec('geunhwa-earth-field.glb',7),
  spec('city-detail.glb',40),
  spec('geunhwa-continuous-grade.glb',3),
  spec('street-first.glb',4),
  spec('street-second.glb',4),
  spec('street-closer-slower.glb',12),
  spec('focus-only.glb',0,true),
  spec('street-first.glb',-100),
  spec('market-road.glb',20),
  spec('far-away.glb',-2),
  spec('edge.glb',3),
  spec('beyond-edge.glb',1),
];
const places=[
  {id:'geunhwa-girls-middle',xy:[50,60]},
  {id:'first',xy:[450,60]},
  {id:'alternate-first',xy:[50,95]},
  {id:'second',xy:[85,60]},
  {id:'closer',xy:[59,60]},
  {id:'outside',xy:[50,2280]},
  {id:'edge',xy:[2250,60]},
  {id:'outside-by-one',xy:[2251,60]},
  {id:'focus',xy:[51,60]},
  {id:'other',xy:[Infinity,0]},
];
const details={
  'geunhwa-girls-middle':assets[10], first:assets[5], 'alternate-first':assets[5],
  second:assets[6], closer:assets[7], outside:assets[11], fringe:assets[12],
  edge:assets[12], 'outside-by-one':assets[13], focus:assets[8],
};
const names=(o:readonly Spec[])=>o.map(s=>s.asset);

test('stream ranking keeps selected and host assets first; ties and boundary distances stay stable',()=>{
  const result=worldStreamOrder(assets,details,places,places[0]);
  assert.deepEqual(names(result),[
    'market-road.glb','geunhwa-continuous-grade.glb','geunhwa-earth-field.glb',
    'road-network-northeast.glb','city-detail.glb','street-closer-slower.glb',
    'street-first.glb','street-second.glb','edge.glb','background.glb','far-away.glb','beyond-edge.glb',
  ]);
  assert.equal(result[6],assets[5]);
});

test('absent and invalid locations retain general priority, stable ties and original objects',()=>{
  const expected=[
    'background.glb','far-away.glb','beyond-edge.glb','geunhwa-continuous-grade.glb',
    'edge.glb','street-first.glb','street-second.glb','geunhwa-earth-field.glb',
    'street-closer-slower.glb','market-road.glb','road-network-northeast.glb','city-detail.glb',
  ];
  for(const active of [undefined,places.at(-1)]){
    const result=worldStreamOrder(assets,details,places,active);
    assert.deepEqual(names(result),expected);
    assert.equal(result[5],assets[5]);
  }
});
