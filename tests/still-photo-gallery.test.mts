import type {GalleryManifest} from '../scripts/still-gallery-types.mts';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFile,readdir,stat} from 'node:fs/promises';
import {join,dirname,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {test} from 'node:test';
const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const docs=join(root,'docs'), pages=join(docs,'photo-gallery');
const regionalAndStudio=/^(bomun|bulguk|city-wide|daereungwon|downtown|east-coast|gampo|hwangridan|north|review|rides|roads|studio|west)\.ko\.md$/;
const manifest=JSON.parse(await readFile(join(root,'data','still-gallery-manifest.json'),'utf8')) as GalleryManifest;
const location='https://github.com/hslcrb/gyeongju-digital-twin/blob/'+manifest.sourceCommit+'/';
test('album links every decoded still to exact original GitHub revision',async()=>{
 const names=(await readdir(pages)).filter(x=>regionalAndStudio.test(x));
 assert.equal(names.length,manifest.regionalPages+1);
 assert.equal(manifest.rows.length,676);
 assert.equal(new Set(manifest.rows.map(r=>r.path)).size,676);
 const contents=await Promise.all([readFile(join(pages,'STILL-PHOTO-GALLERY.ko.md'),'utf8'),...names.map(n=>readFile(join(pages,n),'utf8'))]);
 const all=contents.join('\n');const links=[...all.matchAll(/\]\((https:\/\/github\.com\/[^)]+)\)/g)].map(x=>x[1]);
 const actual=new Set(links);
 for(const r of manifest.rows){
  assert.match(r.path,/\.(?:jpe?g|png|webp)$/);
  assert.match(r.gitBlob,/^[0-9a-f]{40}$/);
  assert(r.width>=64&&r.height>=64&&r.bytes>0);
  assert(actual.has(location+r.path),r.path);
 }
 assert.equal(actual.size,manifest.rows.length,'no extra or omitted original paths');
 const studio=contents[names.indexOf('studio.ko.md')+1];
 assert.equal((studio.match(/\/facility-atlas\//g)||[]).length,46,'46 original day/night sheets');
 assert.equal(manifest.facilityPortraitCount,254);
});
test('only one compact cover per page; all picture/link targets are valid',async()=>{
 const images=new Map(manifest.rows.map(r=>[r.path,r]));
 let coverBytes=0;
 for(const cover of manifest.covers){
  const path=join(docs,'renders/still-gallery',cover.name);
  const b=await readFile(path);
  assert.equal(b.toString('ascii',0,4),'RIFF');assert.equal(b.toString('ascii',8,12),'WEBP');
  assert.equal(b.length,cover.bytes);assert(b.length<100000,cover.name);
  assert(cover.exactRenderPaths.every(x=>images.has(x)));
  coverBytes+=b.length;
 }
 assert.equal(coverBytes,manifest.inlineCoverTotalBytes);assert(coverBytes<700000);
 const main=await readFile(join(pages,'STILL-PHOTO-GALLERY.ko.md'),'utf8');
 for(const path of ['geunhwa-earth-field-after.jpg','cheonmachong-portal-after.jpg','songdaemal-rock-web-after.jpg','skunkworks-after.jpg','cafe-neung-public-after.jpg'])assert(main.includes(path),path);
 assert(!/\.mp4|\.webm|\.gif|<iframe/.test(main));
 const links=[...main.matchAll(/\]\(([a-z][a-z-]+\.ko\.md)\)/g)];
 assert.ok(links.length>=manifest.regionalPages);
 for(const m of links)assert((await stat(join(pages,m[1]))).isFile());
});

test('language editions preserve the same pinned archive, captions and compact editorial stills',async()=>{
 const originals=(await readdir(pages)).filter(n=>regionalAndStudio.test(n));
 const paths=(value:string)=>[...value.matchAll(/\]\((https:\/\/github\.com\/[^)]+)\)/g)].map(x=>x[1]).sort();
 for(const l of ['en','ja']){
  for(const f of originals){
   const ko=await readFile(join(pages,f),'utf8'), alt=await readFile(join(pages,f.replace('.ko.md',`.${l}.md`)),'utf8');
   assert.deepEqual(paths(alt),paths(ko),f);
  }
  assert.deepEqual(paths(await readFile(join(pages,`STILL-PHOTO-GALLERY.${l}.md`),'utf8')),paths(await readFile(join(pages,'STILL-PHOTO-GALLERY.ko.md'),'utf8')));
 }
 const capture=JSON.parse(await readFile(join(root,'data/photo-essay-provenance.json'),'utf8')) as {imagesDirectory:string;images:{file:string;size:number[];bytes:number;sha256:string}[]};
 assert.equal(capture.images.length,5);
 let total=0;
 for(const {file,size,bytes,sha256} of capture.images){
  const data=await readFile(join(root,capture.imagesDirectory,file));
  assert.deepEqual(size,[1600,1000]);assert.equal(data.toString('ascii',8,12),'WEBP');
  assert.equal(data.length,bytes);assert.equal(createHash('sha256').update(data).digest('hex'),sha256);
  assert(bytes<135000);total+=bytes;
  for(const l of ['ko','en','ja'])assert((await readFile(join(pages,`essay.${l}.md`),'utf8')).includes(file));
 }
 assert(total<470000);
 for(const name of ['README.md','README.en.md','README.ja.md']){
  const md=await readFile(join(root,name),'utf8');
  assert.equal((md.match(/!\[/g)||[]).length,1,name);
  assert(md.includes('essay-02-woljeonggyo-bridgebank.webp'),name);
 }
});
