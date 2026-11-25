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
const details: Record<string, unknown> = {};
function detail(ids: string[], asset: string, replacesRegional: boolean, note: string, range?: number) {
  if (!/^[a-z-]+\.glb$/.test(asset)) throw new Error('Invalid detail asset name');
  const blob = bytes('./assets/' + asset);
  if (!blob) return;
  const spec = {asset, revision: revision(blob), replacesRegional, note, range};
  for (const id of ids) details[id] = spec;
}
detail(['hwangridan','central-blocks','taejong-axis'], 'city-detail.glb', true,
  '도심 확대 · 공개 지도 윤곽 · 건물 높이와 재질은 근사', 3.8);
detail(['gampo'], 'gampo.glb', true, '감포항 확대 · 공개 지도 해안·방파제 · 시설은 근사', 3.4);
detail(['bulguk-kindergarten','hwangseong-elementary','geunhwa-girls-middle'],
  'education-exteriors.glb', false, '교육시설 · 위치 표기와 공개 자료 기반 외관 도식');

export default defineConfig({
  base:'./', publicDir:'assets', server:{fs:{strict:true}},
  define:{
    __MODEL_REVISION__:JSON.stringify(revision(model)),
    __DETAIL_LAYERS__:JSON.stringify(details),
    __EXTRA_PLACES__:JSON.stringify([...cityPlaces, ...additions]),
  },
});
