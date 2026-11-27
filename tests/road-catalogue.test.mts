import {parseFixture} from './fixture-json.mts';
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const root=new URL('../',import.meta.url);
test('decode the road catalogue (19 families in the complete checkout, not one proxy)',()=>{
 const local=fileURLToPath(new URL('scripts/audit-road-catalogue.mts',root));
 const hasReleaseSource=existsSync(new URL('data/road-detail.osm.odbl.json.gz',root));
 const proof=parseFixture<{roads:{asset:string;family:string;triangles:number;meshes:number}[];missing:string[];fullyAudited:boolean}>(execFileSync(process.execPath,[local,...(hasReleaseSource?['--require-complete']:[])],{encoding:'utf8'}));
 assert.ok(Array.isArray(proof.roads)&&proof.roads.length>=15);
 assert.equal(proof.roads.length+proof.missing.length,19);
 if(hasReleaseSource)assert.equal(proof.fullyAudited,true);
 for(const r of proof.roads.filter(x=>x.family==='citywide-detailed'))
   assert.ok(r.triangles>1000&&r.meshes>0,r.asset);
 console.log('Road catalogue:',JSON.stringify({layers:proof.roads.length,missing:proof.missing,
   triangles:proof.roads.reduce((x,y)=>x+y.triangles,0),elevationClaim:'model geometry only'}));
});
