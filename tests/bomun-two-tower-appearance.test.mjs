import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {test} from 'node:test'

const read=p=>readFileSync(new URL('../'+p,import.meta.url))
const json=p=>JSON.parse(read(p))
const sum=x=>createHash('sha256').update(x).digest('hex')
const parse=(blob)=>JSON.parse(blob.subarray(20,20+blob.readUInt32LE(12)))

test('twin modern exteriors preserve photographic distinctions and measured visual proof',()=>{
 const report=json('data/bomun-two-tower-render-report.json')
 for (const done of report.revised.rows){
  const file=read('assets/'+done.asset)
  const base=report.base.rows.find(x=>x.asset===done.asset)
  assert.equal(sum(file),done.sha256)
  const info=parse(file)
  assert.equal(done.status,'rendered')
  assert.ok(!info.images?.length)
  for(const phase of ['day','night']){
   const now=done.views[phase],old=base.views[phase]
   assert.notEqual(now.sha256,old.sha256)
   for(const img of [now,old])assert.equal(sum(read(img.file)),img.sha256)
  }
  if(done.id==='gyeongju-tower-city'){
   const liner=info.materials.find(m=>m.name.includes('흑자색 청동 절개면'))
   assert.ok(liner)
   assert.ok(info.materials.some(m=>m.name.includes('전망층 반사 유리')))
   assert.ok(info.nodes.some(n=>n.name?.startsWith('실루엣 절개면 수평 접합선')))
   assert.ok(file.length<1_000_000)
  }else{
   const factor=n=>info.materials.find(m=>m.name===n).pbrMetallicRoughness.baseColorFactor
   const slate=factor('roof-slate'),gold=factor('gold-front')
   assert.ok(slate[2]>slate[0]&&gold[1]>.63&&gold[0]>gold[1])
   assert.equal(done.geometry.triangles,base.geometry.triangles)
   assert.equal(done.geometry.meshes,base.geometry.meshes)
  }
 }
 const e=json('data/gyeongju-tower-placement.json').worldAnchor
 const j=json('data/gyeongju-jungdo-tower-exterior.json').projectedCenter
 const separation=Math.hypot(e[0]*1000-j[0],-e[2]*1000-j[1])
 assert.ok(separation>540&&separation<542)
})
