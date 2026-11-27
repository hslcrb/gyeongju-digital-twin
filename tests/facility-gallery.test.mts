import {parseFixture} from './fixture-json.mts';
import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile,access,readdir} from 'node:fs/promises';
type Shot={sha256:string;calls:number;bytes:number};
type GalleryRow={id:string;title:string;status:'rendered';sha256:string;views:{day:Shot;night:Shot}}|{id:string;title:string;status:'uncovered'|'skipped'|'reference-only'};
const root=new URL('../',import.meta.url),r=(p:string)=>readFile(new URL(p,root),'utf8');
test('day/night editorial gallery accounts for every scoped asset and links real files',async()=>{
 const manifest=parseFixture<{id:string}[]>(await r('data/facility-gallery.json'));
 const report=parseFixture<{confirmed:number;rows:GalleryRow[]}>(await r('data/facility-gallery-report.json'));
 const docPath='docs/photo-gallery/FACILITY-DAY-NIGHT-GALLERY.ko.md';
 const doc=await r(docPath);
 const rows=report.rows;
 assert.equal(rows.length,manifest.length);
 assert.deepEqual(rows.map(x=>x.id),manifest.map(x=>x.id));
 const done=rows.filter(x=>x.status==='rendered');
 assert.equal(done.length,report.confirmed);
 assert.ok(done.length>=100);
 for(const id of ["woljeonggyo","hwangnamgwan","hwangridan-center","gyeongju-world-park","hwangseong-hyundai1-exterior"])assert.ok(done.some(x=>x.id===id),"uncovered model "+id);
 for(const row of done){
  assert.match(row.sha256,/^[a-f0-9]{64}$/);
  assert.notEqual(row.views.day.sha256,row.views.night.sha256);
  for(const v of [row.views.day,row.views.night])assert.ok(v.calls>=3&&v.bytes>3500);
 }
 for(const row of rows.filter(x=>x.status!=='rendered'))assert.ok(doc.includes(row.title),'missing coverage reason '+row.id);
 assert.ok(doc.includes(String(done.length*2)+'컷'));
 const sheets=await readdir(new URL('docs/renders/facility-atlas/',root));
 for(const file of sheets){
  assert.match(file,/^[a-z]+-\d\d\.webp$/);
  const path='docs/renders/facility-atlas/'+file,b=await readFile(new URL(path,root));
  assert.equal(b.toString('ascii',0,4),'RIFF');assert.equal(b.toString('ascii',8,12),'WEBP');
  assert.ok(doc.includes('../'+path.slice(5)));
 }
 assert.ok(sheets.length>=34);
 const paths=[...doc.matchAll(/\]\((\.\.\/renders\/[^()\s]+)\)/g)].map(x=>x[1]);
 assert.ok(paths.length>=sheets.length);
 for(const path of new Set(paths))await access(new URL(path,new URL(docPath,root)));
});
