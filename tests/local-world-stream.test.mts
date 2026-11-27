import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createLocalWorldQueue,localWorldAnchor,localWorldMode,localWorldStreamOrder,localWorldWindowKey} from '../src/local-world-stream.ts';

const layer=(asset:string,priority=11,focusOnly=false)=>({asset:asset+'.glb',priority,focusOnly});
const roads=['central','northeast','northwest','southeast','southwest'].map(x=>layer('road-network-'+x));
const city=layer('city-detail',0),gampo=layer('gampo',1),nature=layer('gampo-nature-coast',2),mark=layer('road-detail',12);
const main=layer('poseok-main-sidewalk',10),alley=layer('poseok1068-paving',10),bays=layer('hwangridan-streetfronts',4);
const far=layer('jeonchon-pine-grove-city',4),only=layer('focus-only',1,true),noPin=layer('poseok-lane-markings',14);
const details={main,alley,far,only},focus={id:'main',xy:[-113,702]},coast={id:'far',xy:[26500,-4800]};
const locations=[focus,coast,{id:'alley',xy:[-67,478]},{id:'only',xy:[-89,710]}];
const all=[city,gampo,nature,main,bays,alley,far,only,mark,noPin,...roads];

test('conservative capability hints only; explicit full mode and local mode still work',()=>{
 assert.equal(localWorldMode({memory:4,cores:12,coarse:false}),true);
 assert.equal(localWorldMode({memory:8,cores:12,coarse:true}),false);
 assert.equal(localWorldMode({coarse:true,cores:8}),true);
 assert.equal(localWorldMode({coarse:false,cores:4}),true);
 assert.equal(localWorldMode({coarse:false,cores:8}),false);
 assert.equal(localWorldMode({coarse:false,saveData:true}),true);
 assert.equal(localWorldMode({coarse:true,saveData:true,override:'full'}),false);
 assert.equal(localWorldMode({coarse:false,override:'local'}),true);
});

test('keep actual regional dependencies and exact roads; distant scenery stays unrequested',()=>{
 const a=localWorldStreamOrder(all,details,locations,focus);
 assert.deepEqual(a.slice(0,2),[main,city]);
 assert.ok(roads.every(r=>a.indexOf(r)<a.indexOf(alley)));
 assert.ok(a.includes(alley)&&a.includes(bays)&&a.includes(noPin)&&a.includes(mark));
 assert.ok(!a.includes(gampo)&&!a.includes(far)&&!a.includes(only));
 const b=localWorldStreamOrder(all,details,locations,coast);
 assert.deepEqual(b.slice(0,2),[far,gampo]);
 assert.ok(b.includes(nature)&&!b.includes(city)&&!b.includes(main));
});

test('roaming anchor ignores an old place and overview starts no area',()=>{
 const ground:[number,number,number]=[-.113,.079,-.702],eye:[number,number,number]=[-.112,.080,-.700];
 assert.equal(localWorldAnchor(eye,ground,false,focus),focus);
 assert.equal(localWorldWindowKey(localWorldAnchor([.01,12,.15],ground,false,focus)),'overview');
 const flight=localWorldAnchor([26.5,.09,4.8],ground,true,focus)!;
 assert.deepEqual(flight,{id:'',xy:[26500,-4800]});
 assert.equal(localWorldWindowKey(flight),'cell:58:-11');
 assert.equal(localWorldWindowKey(focus),'place:main');
});

test('replacing a queue drops old pending requests, retains one in flight, and avoids re-fetch',async()=>{
 const events:string[]=[],states:boolean[]=[];
 let resolve!:()=>void;
 const first=new Promise<void>(r=>resolve=r);
 const queue=createLocalWorldQueue(async spec=>{
  events.push(spec.asset);
  if(spec===main)await first;
  if(spec===city)throw Error('simulated load failure');
 },b=>states.push(b));
 queue.update([main,alley,bays]);
 queue.update([main,city,far,far]);
 assert.deepEqual(events,[main.asset]);
 resolve();await new Promise<void>(r=>setImmediate(r));
 assert.deepEqual(events,[main.asset,city.asset,far.asset]);
 assert.equal(states.at(-1),false);
 queue.update([main,city,far]);await new Promise<void>(r=>setImmediate(r));
 assert.equal(events.length,3);
});

test('a dense window admits at most twelve optional landmarks independently of duplicate pins',()=>{
 const extras=Array.from({length:40},(_,i)=>layer('landmark-'+i,5));
 const layout=Object.fromEntries(extras.map((s,i)=>['p'+i,s]));
 const pins=extras.map((_,i)=>({id:'p'+i,xy:[-113+i*10,702]}));
 const schedule=localWorldStreamOrder([...all,...extras],{...details,...layout},[...locations,...pins,...pins],focus);
 assert.equal(schedule.filter(x=>x.asset.startsWith('landmark-')).length,12);
 assert.ok(schedule.includes(extras[0])&&!schedule.includes(extras.at(-1)!));
});
