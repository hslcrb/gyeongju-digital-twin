/** Rebuild the commit-pinned stills index using Node 22+.
 * node --experimental-strip-types scripts/compose-still-gallery.mts --repo . --out . [--recovered directory] [--rebuild-covers]
 * ImageMagick 6 'convert' is only needed to make covers, not to preserve them.
 */
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {basename, extname, join, resolve} from 'node:path';
import {parseArgs} from 'node:util';
import type {GalleryManifest, GalleryStill} from './still-gallery-types.mts';
const GROUPS: Record<string, readonly [string, string]> = {"hwangridan":["황리단길 · 황남동","카페 · 상점 · 작은 정원"],"daereungwon":["대릉원 · 교촌 · 사적지","천마총 · 봉분 · 돌담 · 월정교"],"downtown":["원도심 · 성동 · 황성","시청 · 시장 · 도서관 · 학교"],"bomun":["보문호 · 보문관광단지","호수 · 숲 · 타워 · 전시장"],"gampo":["감포 · 전촌 · 오류 · 나정","항구 · 송대말 · 해변 · 캠핑장"],"east-coast":["봉길 · 문무대왕면 · 양남","대왕암 · 주상절리 · 암반 해안"],"bulguk":["불국 · 토함산 · 외동","불국사 · 석굴암 · 산림 · 외동 시장"],"west":["서천 · 서부 능선","둔치 · 무열왕릉 · 화랑마을 · 단석산"],"north":["안강 · 천북 · 양동과 북부","양동마을 · 옥산서원 · 지역 시설"],"roads":["경주역 · 고속도로 · 연결 도로","톨게이트 · 철도 · 횡단보도"],"rides":["경주월드 · 드라켄","놀이기구 · 무궁화호 · KTX-산천"],"city-wide":["경주 전역 · 하늘과 숲","도시 원경 · 밤하늘 · 산림"],"review":["화면 검수 · 비교","모바일 · 비행 · 화면 처리 · 참고 컷"]};
const LATEST = ["geunhwa-earth-field-after","cheonmachong-portal-after","songdaemal-rock-web-after","hwangridan-pocket-chromium-after","skunkworks-after","cafe-neung-public-after"];
const SITE_LABELS: Record<string, string> = {"after":"후","before":"전","day":"낮","night":"밤","dusk":"해질녘","base":"기존","candidate":"후보","detail":"상세","overlook":"전망","overview":"전경","context":"주변","facade":"입면","front":"정면","oblique":"사선","web":"웹","browser":"웹","desktop":"PC","mobile":"휴대폰","trail":"길","close":"근접","near":"근접","far":"원경","render":"렌더","blender":"Blender","cycles":"Cycles","public":"공개 구역","exterior":"외관","comparison":"비교","roof":"지붕","approach":"진입","wide":"광각","fallback":"이전 표시","failed":"실패 예시","proof":"검수"};
const {values} = parseArgs({options:{
  repo: {type:'string'}, out:{type:'string'}, recovered:{type:'string'}, 'rebuild-covers':{type:'boolean'},
}});
assert(values.repo && values.out,'--repo and --out are required');
const repo=resolve(values.repo), out=resolve(values.out);
const manifestPath='data/still-gallery-manifest.json';
const coverDirectory='docs/renders/still-gallery';
const m=JSON.parse(readFileSync(join(repo,manifestPath),'utf8')) as GalleryManifest;
const base='https://github.com/hslcrb/gyeongju-digital-twin/blob/'+m.sourceCommit+'/';
function readExact(r:GalleryStill):string {
  const fallback=values.recovered ? [join(values.recovered,basename(r.path))] : [];
  for(const path of [join(repo,r.path),...fallback]){
    if(!existsSync(path)||statSync(path).size!==r.bytes) continue;
    const b=readFileSync(path);
    const sha=createHash('sha1').update(`blob ${b.length}\0`).update(b).digest('hex');
    if(sha===r.gitBlob) return path;
  }
  throw Error('Exact Git blob not present for '+r.path);
}
const files=new Map(m.rows.map(r=>[r.path,readExact(r)]));
const rowsByPath=new Map(m.rows.map(r=>[r.path,r]));
const byStem=new Map(m.rows.filter(r=>r.group!=='studio'&&r.group!=='portraits').map(r=>[stem(r.path),r]));
const table=new Map<string,Map<string,GalleryStill[]>>();
for(const r of m.rows){
  if(!table.has(r.group)) table.set(r.group,new Map());
  const group=table.get(r.group)!;
  if(!group.has(r.site)) group.set(r.site,[]);
  group.get(r.site)!.push(r);
}
function stem(path:string){return basename(path,extname(path));}
function write(name:string, lines:readonly string[]){
  const p=join(out,name);mkdirSync(resolve(p,'..'),{recursive:true});
  writeFileSync(p,lines.join('\n')+'\n');
}
function byPath(a:GalleryStill,b:GalleryStill){
  return a.path < b.path ? -1 : a.path > b.path ? 1 : 0;
}
function label(r:GalleryStill){
  const name=stem(r.path), s=(name.startsWith(r.prefix)?name.slice(r.prefix.length):name).replace(/^-+|-+$/g,'');
  return s.split('-').filter(Boolean).map(x=>SITE_LABELS[x]??x).join(' ')||'원본';
}
function link(t:string,r:GalleryStill){return `[${t}](${base+r.path.split('/').map(encodeURIComponent).join('/')})`;}
function assemble(rows:GalleryStill[]){return rows.map(r=>link(label(r),r)).join(' · ')||'—';}
const latest=m.covers.find(c=>c.name==='latest.webp');
assert(latest);
const page=['# 경주 디지털 트윈 사진첩','','한국어 · [English](STILL-PHOTO-GALLERY.en.md) · [日本語](STILL-PHOTO-GALLERY.ja.md)','','실제 경주 사진이 아닌 디지털 트윈 렌더·뷰어 정지 컷입니다.','',
  `**전체 스틸컷 ${m.rows.length+5}개** = 기존 고정본 ${m.rows.length}개 + 이번 화보 5개 · [127개 모델의 낮·밤 254컷](photo-gallery/studio.ko.md)`,'','## 경주, 아침에서 밤까지','','[새로 찍은 스틸컷 다섯 장](photo-gallery/essay.ko.md): 불국사·보문정·송대말·월정교·경주 중앙시장.','','## 앞서 보강한 장면','',
  '![근화여중 운동장, 천마총, 송대말, 황리단길 쌈지공원, 스컹크웍스, 카페 능](renders/still-gallery/latest.webp)','',
  ...LATEST.map(k=>{const r=byStem.get(k);assert(r);return '- '+link(r.site,r);}),
  '','## 지역별 사진첩','','| 지역 | 장면 | 원본 파일 |','| --- | --- | ---: |',
];
for(const [id,[title,caption]] of Object.entries(GROUPS)){
  const group=table.get(id);
  assert(group&&group.size);
  const lines=[`# ${title}`,'',`한국어 · [English](${id}.en.md) · [日本語](${id}.ja.md)`,'','[사진첩 처음](../STILL-PHOTO-GALLERY.ko.md) · [낮·밤 254컷](studio.ko.md)','',
    `![대표 장면](../renders/still-gallery/${id}.webp)`,'','| 장소 | 낮·시간 미표기 | 밤·해질녘 |','| --- | --- | --- |'];
  for(const [site,views] of group){
    const sorted=[...views].sort((a,b)=>Number(a.light!=='day')-Number(b.light!=='day')
      ||Number(!a.path.includes('after'))-Number(!b.path.includes('after'))
      ||Number(a.path.includes('before'))-Number(b.path.includes('before'))||byPath(a,b));
    lines.push(`| ${site} | ${assemble(sorted.filter(x=>x.light!=='night'))} | ${assemble(sorted.filter(x=>x.light==='night'))} |`);
  }
  write(`docs/photo-gallery/${id}.ko.md`,lines);
  page.push(`| [${title}](photo-gallery/${id}.ko.md) | ${caption} | ${[...group.values()].reduce((n,v)=>n+v.length,0)} |`);
}
page.push('','[낮·밤 촬영판 46장](photo-gallery/studio.ko.md) · [원본 이미지 목록](../data/still-gallery-manifest.json)');
write('docs/STILL-PHOTO-GALLERY.ko.md',page);
const template=readFileSync(join(repo,'docs/FACILITY-DAY-NIGHT-GALLERY.ko.md'),'utf8');
const studio=['# 시설 낮·밤 254컷','','한국어 · [English](studio.en.md) · [日本語](studio.ja.md)','','[사진첩 처음](../STILL-PHOTO-GALLERY.ko.md) · 실제 GLB를 같은 카메라로 찍은 모델 127개, 편집판 46장.',
  '','## 전체 편집판','','| 분야 | 장소 | 낮 · 밤 |','| --- | --- | --- |'];
const sheets=[...template.matchAll(/^\|\s*([^|]+?)\s*\|\s*\[([^\]]+)\]\(renders\/facility-atlas\/[^)]+\)\s*\|\s*([^|]+?)\s*\|/gm)];
assert.equal(sheets.length,m.facilityBoards);
for(const [,family,filename,title] of sheets){
  const r=table.get('studio')?.get(filename)?.[0];assert(r);
  studio.push(`| ${family} | ${title} | ${link(filename,r)} |`);
}
studio.push('','## 개별 원본','','| 장소 | 낮 | 밤 |','| --- | --- | --- |');
const facility=JSON.parse(readFileSync(join(repo,'data/facility-gallery.json'),'utf8')) as Array<{id:string;title:string}>;
const titles=new Map(facility.map(f=>[f.id,f.title]));
const portraits=new Map<string,Partial<Record<'day'|'night',string>>>();
const portraitTable=table.get('portraits');assert(portraitTable);
for(const [_,[r]] of portraitTable){
  const split=stem(r.path).match(/^(.*)-(day|night)$/);
  assert(split);
  const name=split[1], phase=split[2]==='day'?'day':'night';
  if(!portraits.has(name)) portraits.set(name,{});
  portraits.get(name)![phase]=link('원본',r);
}
for(const [id,{day,night}] of portraits) studio.push(`| ${titles.get(id)??id} | ${day??'—'} | ${night??'—'} |`);
write('docs/photo-gallery/studio.ko.md',studio);
const outCovers=join(out,coverDirectory);
mkdirSync(outCovers,{recursive:true});
if(values['rebuild-covers']){
  const cropDir=mkdtempSync(join(tmpdir(),'gj-stills-'));
  const font='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';
  try{
    for(const cover of m.covers){
      const h=20+Math.ceil(cover.exactRenderPaths.length/3)*224;
      const args=['-size',`1024x${h}`,'xc:#171a1c'];
      cover.exactRenderPaths.forEach((path,index)=>{
        const file=files.get(path), row=rowsByPath.get(path);
        assert(file&&row);
        const tile=join(cropDir,index+'.jpg');
        execFileSync('convert',[file,'-auto-orient','-thumbnail','320x181','-background','#101314','-gravity','center','-extent','320x181',tile]);
        const x=18+index%3*334, y=18+Math.floor(index/3)*224;
        args.push(tile,'-geometry',`+${x}+${y}`,'-composite','-fill','#e9e6d5','-font',font,'-pointsize','16','-annotate',`+${x}+${y+203}`,row.site.slice(0,30));
      });
      const dest=join(outCovers,cover.name);
      execFileSync('convert',[...args,'-quality','82',dest]);
      cover.bytes=statSync(dest).size;
    }
  } finally {rmSync(cropDir,{recursive:true,force:true});}
  m.inlineCoverTotalBytes=m.covers.reduce((n,c)=>n+c.bytes,0);
  write(manifestPath,[JSON.stringify(m,null,2)]);
}else{
  for(const c of m.covers){
    const src=join(repo,coverDirectory,c.name), dst=join(outCovers,c.name), b=readFileSync(src);
    assert.equal(b.length,c.bytes,c.name);
    assert.equal(b.toString('ascii',8,12),'WEBP');
    if(src!==dst) copyFileSync(src,dst);
  }
  mkdirSync(join(out,'data'),{recursive:true});
  const original=join(repo,manifestPath), destination=join(out,manifestPath);
  if(original!==destination) copyFileSync(original,destination);
}
console.log(`${files.size} exact originals · ${m.regionalPages} album pages · ${m.facilityBoards} studio boards · ${m.inlineCoverTotalBytes} B covers`);
