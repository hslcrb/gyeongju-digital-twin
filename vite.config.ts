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
const education = bytes('./src/education-exteriors.json');
const additions = education && bytes('./assets/education-exteriors.glb')
  ? JSON.parse(education.toString('utf8')) : [];
const city = bytes('./src/city-detail-places.json');
const cityPlaces = city && bytes('./assets/city-detail.glb') ? JSON.parse(city.toString('utf8')) : [];
const corridor = bytes('./src/gampo-corridor-places.json');
const corridorPlaces = corridor && bytes('./assets/gampo-corridor.glb') ? JSON.parse(corridor.toString('utf8')) : [];
const details: Record<string, unknown> = {};
function detail(ids: string[], asset: string, replacesRegional: boolean, note: string, range?: number, window?: [number,number,number,number], frameAsset?: boolean) {
  if (!/^[a-z-]+\.glb$/.test(asset)) throw new Error('Invalid detail asset name');
  const blob = bytes('./assets/' + asset);
  if (!blob) return;
  const spec = {asset, revision: revision(blob), replacesRegional, note, range, window, frameAsset};
  for (const id of ids) details[id] = spec;
}
detail(['hwangridan','central-blocks','taejong-axis'], 'city-detail.glb', true,
  '도심 확대 · 공개 지도 윤곽 · 건물 높이와 재질은 근사', 3.8, [-.85,-2.39,1.12,.33]);
detail(['gampo'], 'gampo.glb', true, '감포항 확대 · 공개 지도 해안·방파제 · 시설은 근사', 3.4);
detail(['bulguk-kindergarten','hwangseong-elementary','geunhwa-girls-middle'],
  'education-exteriors.glb', false, '교육시설 · 위치 표기와 공개 자료 기반 외관 도식');

detail(['gampo-corridor'], 'gampo-corridor.glb', false,
  '경주 도심–감포항 개관 · 국도4호선 기반 · 통행 안내 아님', undefined, undefined, true);

export default defineConfig({
  base:'./', publicDir:'assets', server:{fs:{strict:true}},
  define:{
    __MODEL_REVISION__:JSON.stringify(revision(model)),
    __DETAIL_LAYERS__:JSON.stringify(details),
    __EXTRA_PLACES__:JSON.stringify([...cityPlaces, ...additions, ...corridorPlaces]),
  },
});
