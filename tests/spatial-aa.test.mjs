import assert from 'node:assert/strict';
import {test} from 'node:test';
import {Camera,Scene} from 'three';
import {loadSource} from './load-source.mjs';
const {createSpatialAA,edgeAAMaximumPixels,requestedSpatialAA}
  =await loadSource('../src/spatial-aa.ts');

const source=new Scene(), view=new Camera();
function fake({width=320,height=180,target=null,scissor=false,x=0}={}){
 const onlyNative=[];
 const renderer={
  saidResolution:false,domElement:new EventTarget(),
  getSize:o=>o.set(width,height),getViewport:o=>o.set(x,0,width,height),getDrawingBufferSize:o=>o.set(width,height),
  getRenderTarget:()=>target,getScissorTest:()=>scissor,xr:{isPresenting:false},
  capabilities:{maxTextureSize:4096},
  render(...a){onlyNative.push(a);},
  copyFramebufferToTexture(){assert.fail('skipped path must never allocate or copy GPU state');},
  getContext(){assert.fail('skipped path must never touch GL');},
 };
 return {renderer,onlyNative};
}
test('edge finish is explicit opt-in; URL fallbacks stay native',()=>{
 assert.equal(requestedSpatialAA('?aa=edge'),true);
 for(const s of ['', '?aa=native','?aa=fxaa','?aa=EDGE','?foo=edge','?aa=']) assert.equal(requestedSpatialAA(s),false,s);
});
test('disabled path is exactly one city render; no shader or extra renderer lookup',()=>{
 const renders=[]; const minimal={render:(...args)=>renders.push(args)};
 const api=createSpatialAA(minimal,false);
 assert.equal(api.render(source,view),'native');
 assert.deepEqual(renders,[[source,view]]);
 api.dispose();
});
test('offscreen, scissor, cropped viewport, and over-budget resolutions retain the original renderer',()=>{
 for(const [args,mode] of [
  [{target:{}},'native'],[{scissor:true},'native'],[{x:3},'native'],
  [{width:1,height:80},'native-budget'],
  [{width:4096,height:Math.ceil(edgeAAMaximumPixels/4096)+1},'native-budget'],
  [{width:5000,height:4},'native-budget'],
 ]){
  const {renderer,onlyNative}=fake(args);const api=createSpatialAA(renderer,true);
  assert.equal(api.render(source,view),mode);assert.deepEqual(onlyNative,[[source,view]]);api.dispose();
 }
});
