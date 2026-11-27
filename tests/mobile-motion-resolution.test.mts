import {test} from 'node:test';
import assert from 'node:assert/strict';
import {PerspectiveCamera} from 'three';
import {createMobileMotionResolution,mobileMotionSettleMs} from '../src/mobile-motion-resolution.ts';
function mock(coarse=true,dpr=3){
 let now=100,ratio=1,frames=0;
 const calls:number[]=[],timers=new Map<ReturnType<typeof setTimeout>,{cb:()=>void;due:number}>();
 const renderer={getPixelRatio:()=>ratio,setPixelRatio:(q:number)=>{ratio=q;calls.push(q);}};
 const quality=createMobileMotionResolution(renderer,{coarse:()=>coarse,deviceRatio:()=>dpr,draw:()=>frames++,
  getNow:()=>now,setWake:(cb,delay)=>{const handle=setTimeout(()=>{},0);clearTimeout(handle);timers.set(handle,{cb,due:now+delay});return handle;},cancelWake:n=>timers.delete(n)});
 return {quality,renderer,calls,frames:()=>frames,camera:new PerspectiveCamera(),timers,
  advance(delta:number){now+=delta;for(const [i,{due,cb}] of Array.from(timers)){if(due<=now){timers.delete(i);cb();}}}};
}
test('coarse motion downsamples once and automatically restores the original still DPR',()=>{
 const r=mock();
 assert.equal(r.quality.frame(r.camera),'idle-quality');assert.equal(r.renderer.getPixelRatio(),1.65);
 r.camera.position.x=.001;
 assert.equal(r.quality.frame(r.camera),'mobile-motion');assert.equal(r.renderer.getPixelRatio(),1.20);
 for(let k=0;k<12;k++){r.advance(16);r.camera.position.x+=.001;r.quality.frame(r.camera);}
 assert.deepEqual(r.calls,[1.65,1.20]);assert.equal(r.timers.size,1);
 r.advance(mobileMotionSettleMs-.01);assert.equal(r.quality.frame(r.camera),'mobile-motion');
 r.advance(10);assert.equal(r.frames(),1);assert.equal(r.quality.frame(r.camera),'idle-quality');
 assert.deepEqual(r.calls,[1.65,1.20,1.65]);
});
test('orientation is motion, but equivalent opposite quaternion and stationary water frames are not',()=>{
 const r=mock();
 r.quality.frame(r.camera);r.camera.quaternion.set(0,0,0,-1);
 assert.equal(r.quality.frame(r.camera),'idle-quality');
 r.camera.rotateY(.15);
 assert.equal(r.quality.frame(r.camera),'mobile-motion');
 r.advance(300);
 for(let j=0;j<60;j++)assert.equal(r.quality.frame(r.camera),'idle-quality');
 r.quality.dispose();assert.equal(r.timers.size,0);
});
test('desktop and native 1× devices preserve existing resolution during camera motion',()=>{
 for(const r of [mock(false,3),mock(true,1)]){
  r.quality.frame(r.camera);r.camera.position.x=2;
  assert.equal(r.quality.frame(r.camera),'idle-quality');
  assert.equal(r.timers.size,0);
 }
});
