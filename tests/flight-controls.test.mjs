import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {PerspectiveCamera} from 'three';
import ts from 'typescript';
const flightUrl=new URL('../src/free-flight.ts',import.meta.url);
const code=ts.transpileModule(readFileSync(flightUrl,'utf8'),{
 compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ESNext},
}).outputText.replace(/from ['"]\.\/flight-solids['"]/,()=> 'from '+JSON.stringify(new URL('../src/flight-solids.ts',import.meta.url).href))
 .replace(/from ['"]\.\/walk-motion['"]/,()=> 'from '+JSON.stringify(new URL('../src/walk-motion.ts',import.meta.url).href))
 .replace(/from ['"]three['"]/,()=> 'from '+JSON.stringify(import.meta.resolve('three')))
 .replace(/from ['"]\.\/flight-terrain['"]/,()=> 'from '+JSON.stringify(new URL('../src/flight-terrain.ts',import.meta.url).href));
const {createFreeFlight}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'));

class Element extends EventTarget {
  tagName='CANVAS'; dataset={}; textContent='';
  attributes=new Map();
  setAttribute(name,value){this.attributes.set(name,value);}
  hasPointerCapture(){return false;}
  focus(){this.focused=true;}
}
function rig(t){
 const win=new EventTarget(),doc=new EventTarget();doc.hidden=false;
 const canvas=new Element(),map=new Element(),button=new Element(),hint=new Element();
 const key=(type,code)=>{
  const event=new Event(type,{cancelable:true});
  Object.defineProperties(event,{code:{value:code},repeat:{value:false}});
  win.dispatchEvent(event);return event;
 };
 let sequence=0;const queue=new Map();
 const stubs={window:win,document:doc,HTMLElement:Element,
  requestAnimationFrame:fn=>{const id=++sequence;queue.set(id,fn);return id;},
  cancelAnimationFrame:id=>queue.delete(id)};
 const restore=[];
 for(const [name,value] of Object.entries(stubs)){
  restore.push([name,Object.getOwnPropertyDescriptor(globalThis,name)]);
  Object.defineProperty(globalThis,name,{value,configurable:true,writable:true});
 }
 t.after(()=>{for(const [key,desc] of restore){if(desc)Object.defineProperty(globalThis,key,desc);else delete globalThis[key];}});
 let now=100;
 const step=(n=1)=>{
  for(let k=0;k<n;k++){
   now+=45;const jobs=[...queue.values()];
   queue.clear();
   for(const job of jobs)job(now);
  }
 };
 const camera=new PerspectiveCamera(45,1,.001,100);camera.position.set(0,.012,.012);
 camera.lookAt(0,.012,0);
 const terrain={ready:true,height:(_x,z)=>z<-.003&&z>-.011?.055:.002};
 const orbitEvents=[];
 const flight=createFreeFlight({camera,canvas,map,button,hint,terrain,draw(){},orbit:v=>orbitEvents.push(v)});
 return {flight,key,step,camera,win,doc,canvas,map,button,terrain,orbitEvents,queue};
}
test('F and E start flight and genuinely raise the camera; Q rests above terrain',t=>{
 const {flight,key,step,camera,map,canvas,terrain}=rig(t);
 assert.ok(key('keydown','KeyF').defaultPrevented&&flight.active&&canvas.focused);
 assert.equal(map.dataset.flight,'active');
 const before=camera.position.y;
 assert.ok(key('keydown','KeyE').defaultPrevented);
 step(12);key('keyup','KeyE');step(3);
 assert.ok(camera.position.y>before+.010);
 key('keydown','KeyQ');step(160);key('keyup','KeyQ');
 const ground=terrain.height(camera.position.x,camera.position.z);
 assert.ok(Math.abs(camera.position.y-ground-.0032)<1e-9);
 assert.equal(map.dataset.flightAgl,'3.20');
});
test('W crosses an actual raised profile, blur stops movement and Esc restores orbit',t=>{
 const {flight,key,step,camera,map,terrain,win,orbitEvents,queue}=rig(t);
 key('keydown','KeyF');
 const z=camera.position.z;
 key('keydown','KeyW');step(36);
 assert.ok(camera.position.z<z-.013);
 assert.ok(camera.position.y>=terrain.height(camera.position.x,camera.position.z)+.0032-1e-9);
 assert.ok(camera.position.y>.055,'the path climbed the raised strip before continuing');
 win.dispatchEvent(new Event('blur'));
 assert.equal(queue.size,0);
 const before=camera.position.clone();step(8);
 assert.ok(camera.position.equals(before));
 key('keydown','Escape');
 assert.ok(!flight.active);
 assert.equal(map.dataset.flight,'off');
 assert.ok(!Object.hasOwn(map.dataset,'flightAgl'));
 assert.deepEqual(orbitEvents,[false,true]);
});
