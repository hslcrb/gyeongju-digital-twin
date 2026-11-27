import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync} from 'node:fs';
import {loadSource} from './load-source.mts';
const {buildReviewQueue,decodeBuildingReviewRow}=await loadSource<typeof import('../scripts/building-review-queue.ts')>('../scripts/building-review-queue.ts');
const unit:Parameters<typeof buildReviewQueue>[1][number]={id:'a',name:'시험면',kind:'면',polygons:[[[[129.20,35.82],[129.23,35.82],[129.23,35.85],[129.20,35.85],[129.20,35.82]]]]};
const row=(id:string,status='no-match-in-base-sources')=>[id,'house',status,0,10,50,null,7];
test('typed building intake separates ownership and aggregate review from real visibility',()=>{
 const rows=[row('w1'),row('r2','shape-review-id'),row('w3','shape-consistent-id')].map(decodeBuildingReviewRow);
 const normal=buildReviewQueue(rows,[unit]);assert.equal(normal.candidateCount,3);
 assert.deepEqual(normal.units[0],{id:'a',name:'시험면',kind:'면',sameId:1,shapeReview:1,unverified:1,ruralResidential:1,withHeightHint:1,batches16:[[0,0,1]]});
 assert.equal(buildReviewQueue(rows,[unit,{...unit,id:'b'}]).units.at(-1)?.unverified,1);
 assert.throws(()=>buildReviewQueue([...rows,rows[1]],[unit]),/Duplicate source ID/);
 assert.throws(()=>decodeBuildingReviewRow(row('w3','unknown')),/Invalid/);
});
test('published aggregate never drops a source row or equates review candidates with missing real buildings',()=>{
 const q=parseFixture<{candidateCount:number;units:{unverified:number;ruralResidential:number}[]}>(readFileSync(new URL('../docs/data/building-review-by-district.json',import.meta.url),'utf8'));
 assert.equal(q.units.length,23);assert.equal(q.candidateCount,7814);
 assert.equal(q.units.reduce((n,u)=>n+u.unverified,0),3756);
 assert.equal(q.units.reduce((n,u)=>n+u.ruralResidential,0),71);
});
