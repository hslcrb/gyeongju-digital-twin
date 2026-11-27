/** Offline reproducible provenance inventory for Git-tracked data/. Node 22.18+. */
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
import {resolve, basename} from 'node:path';
type Entry={path:string;gitBlob:string;bytes:number};
type Source={keys:string[];note:string;docs?:string[]};
const ROOT='71840825d32bc6441cb9d66c2fe86e755f869ff3';
const sourceGuide='docs/DATA-PROVENANCE.ko.md';
const exact:Record<string,Source>={
  'gyeongju-scene.json.gz':{keys:['ngii-derived-sig','copernicus-dem','osm-geofabrik-4502','project-transform'],note:'합성 광역 장면 작업 입력. 전국 PBF·원본 DEM 타일·공식 건물대장이 아니다.',docs:['docs/SOURCES.ko.md']},
  'city-detail.json.gz':{keys:['osm','project-transform'],note:'도심용 지도 도로·건물·지형 가공 입력. 전체 시가지를 조사한 자료가 아니다.',docs:['docs/SOURCES.ko.md','docs/GYEONGJU-BUILDINGS-COVERAGE.ko.md']},
  'gyeongju-admin-20260701.geojson.gz':{keys:['sgis-admdong','project-transform'],note:'2026-07-01 행정동 가공 배포본에서 경주만 추출. 법정동·지번이 아니다.',docs:['docs/ADMIN-BOUNDARIES.ko.md']},
  'gyeongju-buildings-20261124.odbl.json.gz':{keys:['osm-geofabrik-4503','project-transform'],note:'OSM 건물 후보 외곽 데이터. 건축물대장이나 현재 모든 건물 수가 아니다.',docs:['docs/GYEONGJU-BUILDINGS-COVERAGE.ko.md']},
  'gyeongju-building-coverage-audit.odbl.json.gz':{keys:['osm-geofabrik-4503','city-apartment-workbook','project-transform'],note:'OSM 3개 베이스 대조 후보와 경주시 공동주택 목록 가공 정보. 원 XLSX와 공식 건물 외곽은 미포함.',docs:['docs/GYEONGJU-BUILDINGS-COVERAGE.ko.md']},
  'gyeongju-building-coverage-summary.json':{keys:['osm-geofabrik-4503','city-apartment-workbook','project-transform'],note:'위 건물 비교 통계. 목록 행과 건물 외곽은 다른 단위.',docs:['docs/GYEONGJU-BUILDINGS-COVERAGE.ko.md']},
  'road-detail.osm.odbl.json.gz':{keys:['osm-geofabrik-4503','project-transform'],note:'경주시 영역에 맞춰 좁힌 도로 선형 및 선택 태그.',docs:['docs/ROADS.ko.md']},
  'road-streetscape.osm.odbl.json.gz':{keys:['osm','project-transform'],note:'도로 경관 구현용 OSM 가공 경로·지물, 시공 도면 아님.',docs:['docs/ROADS.ko.md']},
  'gampo-osm.odbl.json.gz':{keys:['osm','project-transform'],note:'감포 도로·해안·건물 등에 쓰인 범위 제한 파생 자료.',docs:['docs/GAMPO.ko.md']},
  'gampo-corridor-osm.odbl.json.gz':{keys:['osm','project-transform'],note:'감포 축을 잇는 공개 지도 선형 파생.',docs:['docs/GAMPO-CORRIDOR.ko.md']},
  'gampo-dsm.json.gz':{keys:['copernicus-dem','project-transform'],note:'감포용 DSM 표본을 재가공. 원본 GeoTIFF·실측 바닥 아님.',docs:['docs/GAMPO.ko.md']},
  'gampo-corridor-dsm.json.gz':{keys:['copernicus-dem','project-transform'],note:'감포 연결 지역의 DSM 재표본화 자료.',docs:['docs/GAMPO-CORRIDOR.ko.md']},
  'gampo-nature-shore.json.gz':{keys:['osm','copernicus-dem','city-public-reference','project-transform'],note:'세 자연 해안의 경계와 육지 표고를 결합한 작업 입력. 수심 조사 아님.',docs:['docs/GAMPO-NATURE.ko.md']},
  'gyeongju-forest-coverage.json':{keys:['project-transform'],note:'분포·범위 검토. 각 나무의 실측 목록·실제 수종 조사 아님.',docs:['docs/GYEONGJU-FORESTS.ko.md']},
  'gyeongju-tree-stock.json':{keys:['project-transform'],note:'식생 모델 자산의 출처 인덱스. 묘목 종 분포나 실측 점이 아님.',docs:['docs/GYEONGJU-FORESTS.ko.md']},
  'songdaemal-lighthouse-exterior.json':{keys:['osm','orthophoto-reference','city-public-reference','project-transform'],note:'등대와 암반 기준 추적. 개별 높이·바닥과 등명기 사양은 확인하지 않음.',docs:['docs/SONGDAEMAL-LIGHTHOUSE-EXTERIOR.ko.md','docs/SONGDAEMAL-INTERTIDAL.ko.md']},
  'songdaemal-rock-shore-metrics.json':{keys:['project-transform'],note:'기존 해안 시각화 개선 산출 수치, 관측 조위·수심이 아니다.',docs:['docs/SONGDAEMAL-INTERTIDAL.ko.md']},
  'geunhwa-earth-field.json':{keys:['orthophoto-reference','city-public-reference','project-transform'],note:'운동장 북쪽에서 확인된 시각화 바닥 범위. 학교 전체 조사 아님.',docs:['docs/GEUNHWA-EARTH-FIELD.ko.md']},
  'gyeongju-cityhall-exterior.json':{keys:['osm','orthophoto-reference','city-public-reference','project-transform'],note:'시청 공개 외관의 사진·위치·형상 근사. 청사 도면 아님.',docs:['docs/GYEONGJU-CITYHALL-CAMPUS.ko.md']},
  'premium-dance-building.odbl.json':{keys:['osm','third-party-register-summary','project-transform'],note:'OSM 외곽·공개 사진 및 원본 아닌 대장 재공개 요약. 직접 공식 레코드 확인 아님.',docs:['docs/PREMIUM-DANCE-BUILDING.ko.md']},
  'gyeongju-sipwonppang-frontage.json':{keys:['osm','third-party-register-summary','project-transform'],note:'상점 입면·배치의 다양한 참조 중 제3자 요약은 층수 참고에 한정.',docs:['docs/HWANGRIDAN-STREETFRONTS.ko.md','docs/GYEONGJU-SIPWONPPANG-FRONTAGE.ko.md']},
  'gyeongju-world-park-source.json':{keys:['osm-geofabrik-4503','park-public-reference','project-transform'],note:'공원 공개 지도와 기관 가이드 대조. 시설별 확실성은 자료마다 다름.',docs:['docs/GYEONGJU-WORLD-SOURCES.ko.md']},
  'gyeongju-world-draken-trace.json':{keys:['osm-geofabrik-4503','park-public-reference','project-transform'],note:'드라켄 공개 지도 평면 선형과 창작/높이 보간 입력. 시공 및 운영 사양 아님.',docs:['docs/GYEONGJU-WORLD-SOURCES.ko.md']},
  "cheonmachong-portal-hosts.json":{keys:["project-transform"],note:"실제 GLB 결합용 경량 식별 정보. 국가유산 원문이나 도면이 아니다.",docs:['docs/CHEONMACHONG-PORTAL.ko.md']},
  "dong-toll-approach-context.json":{keys:["osm", "copernicus-dem", "project-transform"],note:"OSM 길과 DSM의 실제 비교용 표본. 공사설계 측량 자료 아님.",docs:['docs/DONGGYEONGJU-TOLL-APPROACH.ko.md']},
  "dong-toll-approach-published.json":{keys:["project-transform"],note:"검토에 사용한 지형과 도로 산출물 식별자. 공식 도로 시공 도면이 아님.",docs:['docs/DONGGYEONGJU-TOLL-APPROACH.ko.md']},
  "gampo-barada-frontage.json":{keys:["osm", "city-public-reference", "orthophoto-reference", "project-transform"],note:"시 관광용 핀과 실제 입면 기준점 분리. 사진 추정 치수.",docs:['docs/GAMPO-BARADA-FRONTAGE.ko.md']},
  "gyeongju-eupseong-exterior.json":{keys:["osm", "project-transform"],note:"공개 지도 성문·벽 외곽과 모델 축. 현장 측정 자료 아님.",docs:['docs/GYEONGJU-EUPSEONG-EXTERIOR.ko.md']},
  "hwangnam-sand-storefront.json":{keys:["osm", "project-transform"],note:"상점 위치점·인접 외곽·작업 기준. 입면 폭·높이는 모델링 근사.",docs:['docs/HWANGNAM-SAND-STOREFRONT.ko.md']},
  "hwangnyong-ruins-exterior.json":{keys:["osm", "heritage-public-reference", "project-transform"],note:"유적 범위와 시각화 배치. 보이지 않는 옛 건물을 재현한 도면 아님.",docs:['docs/HWANGNYONG-RUINS-EXTERIOR.ko.md']},
  "hyanggyo-daeseongjeon-exterior.json":{keys:["osm", "project-transform"],note:"대성전 확인 위치, 공개 지도 외곽, 지붕 종류 제작 선택.",docs:['docs/HYANGGYO-DAESEONGJEON-EXTERIOR.ko.md']},
  "kim-yusin-tomb-exterior.json":{keys:["osm", "heritage-public-reference", "project-transform"],note:"봉분 공개 참고 치수와 시각화 기단·난간을 분리.",docs:['docs/KIM-YUSIN-TOMB-EXTERIOR.ko.md']},
  "misil-cafe-frontage.json":{keys:["osm", "project-transform"],note:"지도 지점·건물과 외부 간판 기준. 확인하지 못한 내부는 제외.",docs:['docs/MISIL-CAFE-FRONTAGE.ko.md']},
  "munhwa-stationery-frontage.json":{keys:["osm", "city-public-reference", "project-transform"],note:"도시 외곽과 공공 출처·현장 외관을 교차 확인한 작업 배치.",docs:['docs/MUNHWA-STATIONERY-FRONTAGE.ko.md']},
  "muyeol-royal-tomb-exterior.json":{keys:["osm", "heritage-public-reference", "project-transform"],note:"공개 봉분 치수와 화면용 형상 치수가 다른 필드로 기록됨.",docs:['docs/MUYEOL-ROYAL-TOMB-EXTERIOR.ko.md']},
  "nawon-five-story-pagoda.json":{keys:["osm", "heritage-public-reference", "orthophoto-reference", "project-transform"],note:"지도 점과 국가유산 설명, 참고 높이 차이를 유지한 외관 근사.",docs:['docs/NAWON-FIVE-STORY-PAGODA.ko.md']},
  "ryomi-hanok-front.json":{keys:["osm", "city-public-reference", "project-transform"],note:"공식 주소 핀과 실제 보이는 외벽, 외형 높이의 작업상 추정.",docs:['docs/RYOMI-HANOK-FRONT.ko.md']},
  "seongdong-market-entrance.json":{keys:["osm", "project-transform"],note:"출입구 외관 및 옆 주차장 구분. 폭·높이는 추정.",docs:['docs/SEONGDONG-MARKET-ENTRANCE.ko.md']},
  "skunkworks-cafe-verification.json":{keys:["project-transform"],note:"로컬 전후 렌더와 메시, 겹침 회귀를 기록한 검수용 산출물.",docs:['docs/SKUNKWORKS-HANOK-CAFE.ko.md']},
  "sorabol-cultural-hall-exterior.json":{keys:["osm", "project-transform"],note:"공개 위치점·건물 외곽과 시각화 벽 길이. 실제 등록 치수 아님.",docs:['docs/SORABOL-CULTURAL-HALL-EXTERIOR.ko.md']},
  "tongiljeon-exterior.json":{keys:["osm", "city-public-reference", "orthophoto-reference", "project-transform"],note:"공개 지도와 항공영상에서 비교한 전각 외곽과 각도.",docs:['docs/TONGILJEON-EXTERIOR.ko.md']},
};
function describe(path:string){
  const file=basename(path);
  const rule=exact[file];
  const quality=/(?:metrics|proof|audit|report|summary|probes|fit|seal|coverage|verification)(?:[-.]|$)|^night-verified-city-layers/.test(file);
  const declaredOsm=/[.]odbl[.]/.test(file);
  const role=quality?'qa-metrics':declaredOsm?'osm-attributed-extract':'.txt'===file.slice(-4)?'authoring-list':'working-data';
  if(rule)return {role:quality?role:'documented-working-data',sourceStatus:'documented-family',sourceKeys:rule.keys,note:rule.note,evidence:rule.docs??[sourceGuide]};
  if(quality)return {role,sourceStatus:'project-output',sourceKeys:['project-transform'],
    note:declaredOsm?'저장소 검수 산출물이며 ODbL 표기 파일. 해당 출처의 범위는 개별 문서 대조.':'저장소 검수·수치 또는 결과 인덱스. 독립적인 원본이나 정확성 보증 아님.',evidence:[sourceGuide]};
  if(declaredOsm)return {role,sourceStatus:'filename-attribution-hint',sourceKeys:['project-transform'],
    note:'파일명 ODbL 표기. OSM 사용 범위, 추가 사진의 권리와 시점은 연결된 항목 문서로 확인.',evidence:[sourceGuide]};
  if(/(?:plan|layout|placement|context|footprint|proxy|preview|control)/.test(file))return {role:'authoring-data',sourceStatus:'manual-file-lineage-review',sourceKeys:['project-transform'],
    note:'편집용 배치·외곽·기준점·대체 조건. 파일명만으로 원천 데이터와 권리를 단정하지 않음.',evidence:[sourceGuide]};
  return {role,sourceStatus:'manual-file-lineage-review',sourceKeys:[],
    note:'물리 파일 검증과 출처 검증은 별개. 개별 개발기와 생성 스크립트로 출처를 추가 확인.',evidence:[sourceGuide]};
}
function args(){
  const out:Record<string,string>={};
  for(let i=2;i<process.argv.length;i+=2){
    const k=process.argv[i],v=process.argv[i+1];
    if(!v||!['--repo','--ref','--tree-tsv','--files','--out'].includes(k)||Object.hasOwn(out,k))throw Error('Unknown or missing argument: '+k);
    out[k]=v;
  }return out;
}
const options=args(),ref=options['--ref']??ROOT;
if(!/^[a-f0-9]{40}$/.test(ref))throw Error('Pin --ref to a full 40-character commit SHA');
const repo=resolve(options['--repo']??'.');
const index=JSON.parse(readFileSync(new URL('./data-provenance-evidence.json',import.meta.url),'utf8')) as {commit:string;paths:Record<string,string[]>};
const reviewed:Record<string,string[]>=index.commit===ref?index.paths:{};
const git=(...a:string[])=>execFileSync('git',a,{cwd:repo,stdio:['ignore','pipe','pipe'],maxBuffer:24*1024*1024});
function parseTree():Entry[]{
 if(options['--tree-tsv']){
  if(!options['--files'])throw Error('--tree-tsv requires --files for content verification');
  return readFileSync(options['--tree-tsv'],'utf8').trim().split('\n').map(line=>{
   const cells=line.replace(/\r$/,'').split('\t');
   if(cells.length!==3||!/^\d+$/.test(cells[2]))throw Error('Invalid tree TSV row');
   const [path,gitBlob,bytes]=cells;return {path,gitBlob,bytes:Number(bytes)};
  });
 }
 const pinned=git('rev-parse','--verify',ref+'^{commit}').toString().trim();
 if(pinned!==ref)throw Error('Ref is not exactly the requested commit');
 return git('ls-tree','-rzl',ref,'--','data/').toString().split('\0').filter(Boolean).map(line=>{
  const a=/^100644 blob ([a-f0-9]{40}) +([0-9]+)\t(.+)$/.exec(line);
  if(!a)throw Error('Unsupported data/ Git tree mode');
  return {path:a[3],gitBlob:a[1],bytes:Number(a[2])};
 });
}
const manifest=parseTree();
if(!manifest.length)throw Error('No data/ index');
const seen=new Set<string>();
const files=manifest.sort((a,b)=>Buffer.compare(Buffer.from(a.path),Buffer.from(b.path))).map(entry=>{
 if(!/^data\/(?:[a-zA-Z0-9][\w.-]*\/)*[a-zA-Z0-9][\w.-]*$/.test(entry.path)||seen.has(entry.path)||
    !/^[a-f0-9]{40}$/.test(entry.gitBlob)||!Number.isSafeInteger(entry.bytes))throw Error('Invalid or duplicate file: '+entry.path);
 seen.add(entry.path);
 const body=options['--files']?readFileSync(resolve(options['--files'],entry.path)):git('show',ref+':'+entry.path);
 const sha1=createHash('sha1').update('blob '+body.length+'\0').update(body).digest('hex');
 if(body.length!==entry.bytes||sha1!==entry.gitBlob)throw Error('Git blob or byte count mismatch: '+entry.path);
 const d=describe(entry.path),mentions=reviewed[entry.path]??[];
 return {...entry,sha256:createHash('sha256').update(body).digest('hex'),...d,
   sourceStatus:mentions.length&&d.sourceStatus==='manual-file-lineage-review'?'file-references-collected':d.sourceStatus,
   references:mentions};
});
const count=(k:'role'|'sourceStatus')=>{
 const c:Record<string,number>={};
 for(const f of files)c[f[k]]=(c[f[k]]??0)+1;
 return Object.fromEntries(Object.entries(c).sort());
};
const result=JSON.stringify({
 schemaVersion:1,commit:ref,scope:'Git-tracked data/ regular files only',
 guide:sourceGuide,fileCount:files.length,filesWithExplicitFileReferences:files.filter(f=>f.references.length).length,totalBytes:files.reduce((sum,f)=>sum+f.bytes,0),
 roleCounts:count('role'),sourceStatusCounts:count('sourceStatus'),files,
},null,2)+'\n';
if(options['--out'])writeFileSync(options['--out'],result);else process.stdout.write(result);
