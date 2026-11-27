import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync,writeFileSync,mkdtempSync,rmSync,existsSync} from 'node:fs';
import {join,resolve} from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath} from 'node:url';
import {execFileSync} from 'node:child_process';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import type {PackDocument,PackNode,PackPrimitive} from '../scripts/glb-pack-types.ts';
type PackCase={name:string;focus?:string;keys?:string[];prefix?:string;batch?:string;single?:string};
const simple=['bomun-shore','bonggil-landward','cheoksa-rock','haseo-jinri','jeonchon-rock','plaza','terminal-paint'];
const paired:PackCase[]=[
 {name:'bomun-north',focus:'bomun-north-verge-focus',keys:['pine_0','pine_1'],single:'Canopy_0_2'},
 {name:'bomun-woodland',focus:'bomun-woodland-focus',keys:['pine_0','pine_1'],single:'Pine_0_2'},
 {name:'buk',focus:'bukcheon-flower-verge-focus',keys:['0','1','2','3'],prefix:'BukFarPrototype_',batch:'BukFlowerBucket_0_alpha',single:'BukPlant_0_2'},
 {name:'east-historic-keep-instances',focus:'east-historic-garden-focus',keys:Array.from({length:8},(_,i)=>'pine_'+i)},
 {name:'gwanseong',focus:'gwanseong-pine-edge-focus',keys:['pine_0','pine_1'],single:'Pine_0_2'},
 {name:'hill',focus:'danseok-hill-wood-edge-focus',keys:Array.from({length:5},(_,i)=>'pine_'+i),batch:'Pine_0_2'},
 {name:'hwangseong-park',focus:'hwangseong-park-focus',keys:Array.from({length:6},(_,i)=>'pine_'+i),single:'Pine_0_2'},
 {name:'oreung-keep-instances',focus:'oreung-exterior-focus',keys:['pine_0','pine_1'],single:'Pine_0_2'},
 {name:'samneung-keep-instances',focus:'samneung-exterior-focus',keys:['pine_0','pine_1'],single:'Pine_0_2'},
 {name:'seocheon',focus:'seocheon-left-bank-focus',keys:Array.from({length:4},(_,i)=>'pine_'+i),single:'Pine_0_2'},
 {name:'toham-wood',focus:'toham-woody-slope-focus',keys:['0','1','2','3'],prefix:'TohamFarPrototype_',batch:'TohamPlantBucket_0_alpha',single:'TohamStem_0_2'},
];
const cases:PackCase[]=[...simple.map(name=>({name})),...paired,{name:'gyerim-woodland'},{name:'gampo-market-local'}];
function fixture(spec:PackCase){
 const f=Buffer.alloc(108);
 const data=[0,0,0,1,0,0,0,1,0,0,0,1,0,0,1,0,0,1,.26,.30,.35,.31,.23,.78,.16,.5,.94];
 data.forEach((v,i)=>f.writeFloatLE(v,i*4));
 const a:PackDocument['accessors']=[0,1,2].map(bufferView=>({bufferView,componentType:5126,count:3,type:'VEC3'}));
 a[0].min=[0,0,0];a[0].max=[1,1,0];
 const attrs:PackPrimitive={attributes:{POSITION:0,NORMAL:1,COLOR_0:2},material:0};
 const mats=spec.name==='gyerim-woodland'?Array.from({length:6},(_,i)=>({name:i===5?'Packed trail edge':'Weathered path '+i})):[{name:'fixture'}];
 const primitives=mats.map((_m,i)=>({...attrs,material:i}));
 const nodes:PackNode[]=spec.focus?[{name:spec.focus,children:[]}]:[{name:'Fixture',mesh:0}];
 if(spec.focus){
  for(const key of spec.keys!){nodes[0].children!.push(nodes.length);nodes.push({name:(spec.prefix??'GardenFarPrototype_')+key,mesh:0});}
  if(spec.name==='hill'){nodes[0].children!.push(nodes.length);nodes.push({name:spec.batch,mesh:0});}
  else {
   nodes[0].children!.push(nodes.length);
   nodes.push({name:spec.batch??'초화묶음_0_pine_0_fixture',mesh:0,extensions:{EXT_mesh_gpu_instancing:{attributes:{TRANSLATION:0}}}});
   if(spec.single){
    nodes[0].children!.push(nodes.length);
    nodes.push({name:spec.batch??'초화묶음_1_pine_0_fixture',children:[nodes.length+1]});
    nodes.push({name:spec.single,mesh:0});
   }
  }
 }
 const doc={asset:{version:'2.0'},scene:0,scenes:[{nodes:[0]}],nodes,materials:mats,meshes:[{primitives}],accessors:a,
   bufferViews:[0,1,2].map(i=>({buffer:0,byteOffset:i*36,byteLength:36,target:34962})),buffers:[{byteLength:f.length}]};
 const json=Buffer.from(JSON.stringify(doc));const j=Buffer.concat([json,Buffer.alloc((4-json.length%4)%4,32)]);
 const b=Buffer.alloc(28);b.write('glTF');b.writeUInt32LE(2,4);b.writeUInt32LE(28+j.length+f.length,8);
 b.writeUInt32LE(j.length,12);b.write('JSON',16);b.writeUInt32LE(f.length,20);b.write('BIN\0',24);
 return Buffer.concat([b.subarray(0,20),j,b.subarray(20),f]);
}
const repo=fileURLToPath(new URL('../',import.meta.url));
test('all 20 standalone packers retain their formats and pass native Node runtime',async()=>{
 await MeshoptDecoder.ready;
 const tmp=mkdtempSync(join(tmpdir(),'gyeongju-pack-parity-'));
 try{
 for(const spec of cases){
  const input=join(tmp,'in.glb'),ts=join(tmp,'ts.glb'),js=join(tmp,'js.glb'),placement=join(tmp,'p.json');
  writeFileSync(input,fixture(spec));writeFileSync(placement,JSON.stringify({anchorWorld:[0,0,0]}));
  const run=(p:string,to:string)=>execFileSync(process.execPath,[p,input,...(spec.name==='gampo-market-local'?[placement]:[]),to],{cwd:repo,stdio:'pipe'});
  run(resolve(repo,'scripts/pack-'+spec.name+'.mts'),ts);
  const out=readFileSync(ts),end=20+out.readUInt32LE(12);
  const doc=JSON.parse(out.toString('utf8',20,end)) as PackDocument;
  assert.equal(out.length,out.readUInt32LE(8),spec.name);
  if(spec.name==='gyerim-woodland'){
    assert.deepEqual(doc.nodes.map(n=>n.name),['Gyerim_walkway_gravel','Gyerim_walkway_edges_and_base']);
    assert.deepEqual(doc.meshes.map(m=>m.primitives.length),[5,1]);
  }else {
    assert.ok(doc.extensionsRequired?.includes('EXT_meshopt_compression'),spec.name);
    if(spec.focus)assert.ok(doc.nodes.some(n=>/Far_/.test(n.name??'')),spec.name);
    if(spec.name==='gampo-market-local')assert.ok(doc.nodes.some(n=>n.name==='GampoMarket_MetreOrigin'));
    const bin=out.subarray(end+8);
    for(const v of doc.bufferViews){
      const e=v.extensions?.EXT_meshopt_compression as {byteLength:number;byteStride:number;count:number;byteOffset:number;mode:string;filter?:string}|undefined;
      if(!e)continue;
      const dec=Buffer.alloc(e.count*e.byteStride);
      MeshoptDecoder.decodeGltfBuffer(dec,e.count,e.byteStride,bin.subarray(e.byteOffset,e.byteOffset+e.byteLength),e.mode,e.filter??'NONE');
      assert.ok(dec.length>0);
    }
  }
  const legacy=process.env.LEGACY_PACK_ROOT;
  if(legacy){
    const file=resolve(legacy,'scripts/pack-'+spec.name+'.mjs');
    assert.ok(existsSync(file));
    run(file,js);assert.ok(readFileSync(js).equals(out),'JS/TS parity '+spec.name);
  }
 }
 }finally{rmSync(tmp,{recursive:true,force:true});}
});
