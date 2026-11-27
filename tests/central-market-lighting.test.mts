import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Group,PointLight} from 'three';
import {loadSource} from './load-source.mts';
const {createCentralMarketLighting}=await loadSource<typeof import('../src/central-market-lighting.ts')>('../src/central-market-lighting.ts');
test('market night fills only run in the two mounted public views',()=>{
 const root=new Group(),update=createCentralMarketLighting(root);
 assert.ok(root.children.every(l=>l instanceof PointLight&&l.castShadow===false&&l.distance<=.022));
 const states=()=>root.children.map(l=>l.visible);
 assert.deepEqual(states(),[false,false]);
 for(const [place,ready,alto] of [[undefined,true,-9],['munmu',true,-18],['central-market',false,-12],['central-market',true,9]] as const){
   update(place,ready,alto);
   assert.deepEqual(states(),[false,false]);
 }
 update('central-night-market-arcade',true,-3);
 assert.deepEqual(states(),[true,true]);
 const lights=root.children.filter(l=>l instanceof PointLight);
 const stage=lights.map(l=>l.intensity);
 assert.equal(lights.length,root.children.length);
 update('central-market',true,-14);
 assert.ok(lights.every((l,i)=>l.intensity>stage[i]));
});
