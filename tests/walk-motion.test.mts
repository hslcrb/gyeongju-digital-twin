import {test} from 'node:test';
import assert from 'node:assert/strict';
import {Vector3} from 'three';
import {walkStart,advanceWalk,walkEye,walkCameraNear,walkRadius} from '../src/walk-motion.ts';
type Support=Parameters<typeof advanceWalk>[3];
const dry=()=>({height:.1});
test('default permits ordinary dry surfaces with stable eye height',()=>{
 const p=new Vector3(0,.1+walkEye,0);
 const result=advanceWalk(p,.002,0,dry);
 assert.ok(result.moved);assert.ok(Math.abs(p.x-.002)<1e-9);assert.equal(p.y,.1+walkEye);
});
test('substeps stop at water, cliffs, steep slopes and actual wall sweeps',()=>{
 const cases:readonly (readonly [string,Support])[]=[['water',x=>x>.0006?{height:.1,blocked:'water'}:{height:.1}],['drop',x=>({height:x>.0006?.095:.1})],['steep',x=>({height:x>.0006?.104:.1})]];
 for(const [reason,support] of cases){
  const p=new Vector3(0,.1+walkEye,0);
  const result=advanceWalk(p,.003,0,support);assert.equal(result.obstacle,reason);assert.ok(p.x>0&&p.x<=.0006);
 }
 const p=new Vector3(0,.1+walkEye,0);
 const hit=advanceWalk(p,.004,0,dry,(from,d,r)=>{assert.equal(r,walkRadius);return from.x+d.x>.001?.5:1;});
 assert.equal(hit.obstacle,'solid');assert.ok(p.x>0&&p.x<=.001);
});
test('a thin lost surface is checked, not jumped across; normal ground allows retreat',()=>{
 const p=new Vector3(0,.1+walkEye,0);
 const support:Support=x=>x>.00018&&x<.0005?undefined:{height:.1};
 const r=advanceWalk(p,.001,0,support);assert.equal(r.obstacle,'unmapped');assert.ok(p.x<.00018);
 assert.ok(advanceWalk(p,-.001,0,support).moved);
});
test('safe projected start skips blocked water and a roof, ultrawide stays within body',()=>{
 const p=walkStart(new Vector3(0,.12,0),x=>x<.001?{height:.1,blocked:'water'}:{height:.1},
   (f,d)=>d.y<0&&f.x<.004?.25:1);
 assert.ok(p);assert.ok(p.x>=.004);assert.equal(p.y,.1+walkEye);
 const v=Math.tan(96*Math.PI/360),near=walkCameraNear(96,3.6);
 assert.ok(near*Math.hypot(1,v,3.6*v)<walkRadius);
});
