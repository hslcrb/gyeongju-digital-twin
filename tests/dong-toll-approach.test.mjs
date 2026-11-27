import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {verifiedDongToll} from '../scripts/dong-toll-approach-readiness.mjs'
import {dongTollReady, dongObsoleteTollFace, dongRoadFeature, dongExpressRamp, DONG_TOLL_ASSET} from '../src/dong-toll-approach.ts'
const file=p=>readFileSync(new URL('../'+p,import.meta.url))
const proof=JSON.parse(file('data/dong-toll-approach-proof.json'))
const bytes=name=>file('assets/'+name)
const sha=x=>createHash('sha256').update(x).digest('hex')
test('dong toll only takes ownership with exactly the regraded native release geometry and every local source',()=>{
  const active=verifiedDongToll(proof,bytes)
  assert.deepEqual(active,proof.runtime)
  for(const name of Object.keys(active.assets)){
    assert.equal(verifiedDongToll(proof,n=>n===name?null:bytes(n)),null)
    assert.equal(verifiedDongToll(proof,n=>n===name?Buffer.from('stale'):bytes(n)),null)
  }
  const layers=new Map(Object.entries(active.assets).map(([k,v])=>[k,{userData:{dongTollSha:v}}]))
  assert.equal(dongTollReady(layers,active),true)
  layers.get(DONG_TOLL_ASSET).userData.dongTollSha='stale'
  assert.equal(dongTollReady(layers,active),false)
  assert.equal(dongTollReady(layers,null),false)
})
test('dong toll surface seam and service continuity have evidence, not fictional lane count',()=>{
  assert.deepEqual(proof.keptSurfaceWays,[389527422,550097604,1010955825,1010955826,1010955827])
  assert.deepEqual(proof.excludedBelowGradeWays,[1010955828])
  assert.ok(proof.mesh.topTriangles>1000)
  assert.ok(proof.mesh.maxTerrainSeamErrorM<.035)
  assert.ok(proof.mesh.maxRoadSeamErrorM<.09)
  assert.ok(proof.mesh.innerPlazaSlope<.04)
  assert.equal(proof.assumedLaneCount,null)
  const data=bytes(DONG_TOLL_ASSET)
  const j=JSON.parse(data.subarray(20,20+data.readUInt32LE(12)))
  assert.ok(j.nodes.some(n=>n.name==='DongToll_DSM_PhysicalInset'))
  assert.ok(j.nodes.some(n=>n.name==='DongToll_Closed_Pavement'))
  assert.ok(j.nodes.some(n=>n.name==='DongToll_White_Edge_Only'))
  assert.equal(sha(data),proof.runtime.assets[DONG_TOLL_ASSET])
})

const {Vector3,DoubleSide,Raycaster,Box3}=await import('three')
const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
const {MeshoptDecoder}=await import('three/addons/libs/meshopt_decoder.module.js')
const load=async name=>{
 const {scene}=await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(Uint8Array.from(bytes(name)).buffer,'')
 scene.updateMatrixWorld(true);return scene
}
const named=(scene,rx)=>{
 const a=[]
 scene.traverse(x=>{if(x.isMesh&&rx.test(x.parent?.isGroup&&/^DongToll/.test(x.parent.name)?x.parent.name:x.name)){
   if(Array.isArray(x.material))x.material.forEach(m=>m.side=DoubleSide);else x.material.side=DoubleSide
   if(new Box3().setFromObject(x).intersectsBox(new Box3(new Vector3(20.105,0,5.805),new Vector3(20.44,.4,6.145))))a.push(x)
 }})
 return a
}
const shoot=(objects,x,y)=>{
 const ray=new Raycaster(new Vector3(x/1000,.33,-y/1000),new Vector3(0,-1,0))
 return ray.intersectObjects(objects,false)[0]?.point.y*1000
}
test('packed mesh actually hits both ramps and joins the existing road and regional ground',async()=>{
 const [approach,region,network]=await Promise.all([DONG_TOLL_ASSET,'gyeongju.glb','road-network-southeast.glb'].map(load))
 const top=named(approach,/^DongToll_Closed_Pavement/), ground=named(approach,/^DongToll_DSM/)
 const oldDsm=named(region,/Copernicus/),oldRoad=named(network,/^Surface_Public_Asphalt/)
 assert.ok(top.length&&ground.length&&oldDsm.length&&oldRoad.length)
 const outer=[[20110.01,-6040],[20110.01,-5930],[20434.99,-5980],[20434.99,-6038],[20211,-5810.01],[20350,-6139.99]]
 const differences=outer.map(([x,y])=>Math.abs(shoot(ground,x,y)-shoot(oldDsm,x,y)))
 assert.ok(differences.every(x=>Number.isFinite(x)&&x<.035),differences)
 const rim=[[20110.05,-5834.9],[20110.05,-5813.7],[20434.95,-6094.8],[20434.95,-6084.8]]
 const roadDiff=rim.map(([x,y])=>Math.abs(shoot(top,x,y)-shoot(oldRoad,x,y)))
 assert.ok(roadDiff.every(x=>Number.isFinite(x)&&x<.095),roadDiff)
 const plaza=[[20251.63,-5976.534],[20256.882,-5961.209],[20246,-5972],[20262,-5965]].map(([x,y])=>shoot(top,x,y))
 assert.ok(plaza.every(x=>x>131&&x<132)&&Math.max(...plaza)-Math.min(...plaza)<.28,plaza)
 console.log('actual packed terrain rim',differences,'pavement rims',roadDiff,'forecourt samples',plaza)
})

test('masks select the actual sanitized legacy road names, not the booth, canopy, mainline or bridge', async()=>{
 const [toll,express]=await Promise.all(['gyeongju-dong-toll.glb','gyeongju-expressways.glb'].map(load))
 const yard=named(toll,/^dong-toll_/)
 const old=yard.filter(x=>dongObsoleteTollFace(x.name))
 assert.equal(old.length,5)
 assert.ok(old.some(x=>/요금광장/.test(x.name)))
 assert.ok(yard.filter(x=>!old.includes(x)).some(x=>/캐노피/.test(x.name)))
 assert.ok(yard.filter(x=>!old.includes(x)).some(x=>/수납_부스/.test(x.name)))
 const hits=[]
 express.traverse(x=>{if(x.isMesh&&dongExpressRamp(dongRoadFeature(x.name,x.parent?.name)))hits.push(x)})
 assert.ok(hits.some(x=>x.name.startsWith('mesh_')&&x.parent.name==='Expressway_Ramp_65'))
 assert.ok(!hits.some(x=>/Bridge|Main|_1$/.test(x.parent.name)))
})

test('two rebased toll islands touch the new deck and every column stays under the original canopy',async()=>{
 const s=await load(DONG_TOLL_ASSET),g=named(s,/^DongToll_Closed_Pavement/)
 assert.equal(proof.mesh.groundedFixtureMeshes,7)
 const list=named(s,/^DongToll_Fixture_/)
 assert.equal(list.length,6)
 const column=named(s,/^DongToll_Canopy_Grounded_Columns/)
 assert.equal(column.length,1)
 for(const [x,y] of [[20243.86,-5982.27],[20247.99,-5977.28],[20255.12,-5968.65],[20260,-5962.75]]){
  const deck=shoot(g,x,y);assert.ok(deck>131&&deck<132)
  const cap=shoot(column,x,y);assert.ok(cap>136&&cap<137)
  const rise=new Raycaster(new Vector3(x/1000,(deck-.35)/1000,-y/1000),new Vector3(0,1,0))
  const foot=rise.intersectObjects(column,false)[0]?.point.y*1000
  assert.ok(foot>=deck-.17&&foot<=deck+.01,{foot,deck})
 }
})
