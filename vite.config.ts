import {createHash} from 'node:crypto';
import {existsSync, readFileSync} from 'node:fs';
import {defineConfig} from 'vite';

function bytes(path: string) {
  const url = new URL(path, import.meta.url);
  return existsSync(url) ? readFileSync(url) : undefined;
}
function revision(data: Buffer) {
  return createHash('sha256').update(data).digest('hex').slice(0, 12);
}

const model = bytes('./assets/gyeongju.glb');
if (!model) throw new Error('Missing regional model assets/gyeongju.glb');
const schoolFacade='./assets/geunhwa-middle-exterior.glb';
const education = bytes('./src/education-exteriors.json');
const additions = education && bytes('./assets/education-exteriors.glb')
  ? JSON.parse(education.toString('utf8')) as {id:string; detail:string; exteriorConfidence:string}[] : [];
if (!bytes(schoolFacade)) {
  const place=additions.find(p=>p.id==='geunhwa-girls-middle');
  if (place) {
    place.detail='여중·여고 공유 부지의 위치 표식 · 본관 외관 파일 없음';
    place.exteriorConfidence='site-marker-only';
  }
}
const city = bytes('./src/city-detail-places.json');
const cityPlaces = city && bytes('./assets/city-detail.glb') ? JSON.parse(city.toString('utf8')) : [];
const corridor = bytes('./src/gampo-corridor-places.json');
const corridorPlaces = corridor && bytes('./assets/gampo-corridor.glb') ? JSON.parse(corridor.toString('utf8')) : [];
const frontage = bytes('./src/hwangnamgwan-place.json');
const frontagePlaces = frontage && bytes('./assets/hwangnamgwan.glb') ? JSON.parse(frontage.toString('utf8')) : [];
const centers = bytes('./src/hwangridan-center-place.json');
const centerPlaces = centers && bytes('./assets/hwangridan-center.glb') ? JSON.parse(centers.toString('utf8')) : [];
const details: Record<string, unknown> = {};
function detail(ids: string[], asset: string, replacesRegional: boolean, note: string, range?: number, window?: [number,number,number,number], frameAsset?: boolean, frameDirection?: [number,number,number]) {
  if (!/^[a-z-]+\.glb$/.test(asset)) throw new Error('Invalid detail asset name');
  const blob = bytes('./assets/' + asset);
  if (!blob) return;
  const spec = {asset, revision: revision(blob), replacesRegional, note, range, window, frameAsset, frameDirection};
  for (const id of ids) details[id] = spec;
}
detail(['hwangridan','central-blocks','taejong-axis'], 'city-detail.glb', true,
  '도심 확대 · 공개 지도 윤곽 · 건물 높이와 재질은 근사', 3.8, [-.85,-2.39,1.12,.33]);
detail(['gampo'], 'gampo.glb', true, '감포항 확대 · 공개 지도 해안·방파제 · 시설은 근사', 3.4);
detail(['bulguk-kindergarten','hwangseong-elementary','geunhwa-girls-middle'],
  'education-exteriors.glb', false, '교육시설 · 위치 표기와 공개 자료 기반 외관 도식');
// Keep the shared schematic as the build fallback if the optional facade is absent.
detail(['geunhwa-girls-middle'], 'geunhwa-middle-exterior.glb', true,
  '근화여중 본관 외관 · 2023년 실사진 기준 · 치수와 후면은 근사', .27, undefined, true, [-.20,.16,1]);

detail(['gampo-corridor'], 'gampo-corridor.glb', false,
  '경주 도심–감포항 개관 · 국도4호선 기반 · 통행 안내 아님', undefined, undefined, true);

detail(['hwangnamgwan-frontage'], 'hwangnamgwan.glb', true,
  '황남관 정면 · 실사진으로 재구성 · 치수는 근사', .14, undefined, true, [-1,.15,.07]);

detail(['hwangridan-center'], 'hwangridan-center.glb', true,
  '생활문화센터 · 2026년 외관 사진과 경사로 자료 · 치수 근사', .13, undefined, true, [.35,.24,1]);
detail(['cheomseongdae'], 'cheomseongdae.glb', true,
  '첨성대 · 국가유산·공개 실측 자료 기반 · 풍화와 이음은 근사', .10, undefined, true, [.37,.20,.98]);

detail(['woljeonggyo'], 'woljeonggyo.glb', true,
  '월정교 · 경주시 복원 자료와 외관 사진 기반 · 부재 치수 근사', .33, undefined, true, [-.95,.34,.50]);

export default defineConfig({
  base:'./', publicDir:'assets', server:{fs:{strict:true}},
  define:{
    __MODEL_REVISION__:JSON.stringify(revision(model)),
    __DETAIL_LAYERS__:JSON.stringify(details),
    __EXTRA_PLACES__:JSON.stringify([...cityPlaces, ...additions, ...corridorPlaces, ...frontagePlaces, ...centerPlaces]),
  },
});
