import {parseFixture} from './fixture-json.mts';
import {Mesh} from 'three';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {Box3,Vector3,Raycaster} from 'three';
const stem='songdaemal-lighthouse-exterior',f=(p:string)=>readFile(new URL('../'+p,import.meta.url));
async function load(p:string){const b=await f(p);return (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(b).buffer,'')).scene;}
test('Songdaemal round shaft and stone pagoda are distinct from each other and the breakwater',async()=>{
 const d=parseFixture<typeof import('../data/songdaemal-lighthouse-exterior.json')>((await f('data/'+stem+'.json')).toString('utf8')),m=parseFixture<typeof import('../data/songdaemal-lighthouse-exterior-metrics.json')>((await f('data/'+stem+'-metrics.json')).toString('utf8'));
 assert.equal(d.newLighthouseNode,13729267611);assert.equal(d.nearOsmCoastWay,576409430);
 assert.equal(d.rockTraces.length,4);
 assert.ok(Math.hypot(...m.towerParts[0].centerXYM.map((p,i)=>p-m.towerParts[1].centerXYM[i]))>40);
 const s=await load('assets/'+stem+'.glb');s.updateMatrixWorld(true);
 const r=s.getObjectByName(m.focusNode);assert.ok(r);assert.equal(r.userData.osm_anchor,'13729267611');
 const q=r.getWorldPosition(new Vector3());assert.ok(Math.abs(q.x*1e3-m.centerXYM[0])<.02);
 assert.ok(Math.abs(-q.z*1e3-m.centerXYM[1])<.02&&Math.abs(q.y*1e3-m.visualBaseM)<.02);
 assert.equal(r.children.length,m.meshCount);
 assert.ok(r.children.some(n=>n.name.includes('tapered_cylindrical_white_shaft')));
 for(let i=1;i<=3;i++)assert.ok(r.children.some(n=>n.name.includes('pagoda_stage_'+i+'_flared_stone')));
 for(const trace of d.rockTraces)assert.ok(r.children.some(n=>n.name.includes(trace.id)&&n.name.includes("irregular")),trace.id);
});
test('tower foundations actually occupy the existing Gampo terrain height at their centers',async()=>{
 const m=parseFixture<typeof import('../data/songdaemal-lighthouse-exterior-metrics.json')>((await f('data/'+stem+'-metrics.json')).toString('utf8'));
 const a=await load('assets/'+stem+'.glb'),base=await load('assets/gampo.glb');
 a.updateMatrixWorld(true);base.updateMatrixWorld(true);
 const roofs:Mesh[]=[];
 base.traverse(o=>{if((o instanceof Mesh)&&o.name.includes('DSM'))roofs.push(o);});
 const root=a.getObjectByName(m.focusNode);
 for (const site of m.towerParts){
  const [x,y]=site.centerXYM.map(v=>v*.001);
  const ray=new Raycaster(new Vector3(x,1,-y),new Vector3(0,-1,0));
  const hit=ray.intersectObjects(roofs,false)[0];assert.ok(hit,site.id);
  assert.ok(Math.abs(hit.point.y*1000-site.terrainProbeM[0])<.12);
  assert.ok(root);const part=root.children.find(o=>o.name.includes(site.id==='old-round'?'plinth_seated_into_cape':'footing_seated_into_grade'));
  assert.ok(part);
  const bounds=new Box3().setFromObject(part);
  assert.ok(bounds.min.y-hit.point.y<=.0002);
  assert.ok(hit.point.y-bounds.max.y<=.003);
 }
});
